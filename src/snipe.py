import requests as r
import time
import threading
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from genusername import gen

robloxApi = "https://auth.roblox.com/v1/usernames/validate"
batchApi = "https://users.roblox.com/v1/usernames/users"

TAKEN_FILE = "taken.txt"
VALID_FILE = "valid.txt"

session = r.Session()

_xcsrf_token = None
_token_time = 0
last_request_time = 0
lock = threading.Lock()
file_lock = threading.Lock()
_window_until = 0.0

TOKEN_TTL = 60 * 20
REQUEST_DELAY = 0.25
BATCH_SIZE = 100

_base_headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Content-Type": "application/json;charset=UTF-8",
}

def _load_taken():
    if not os.path.exists(TAKEN_FILE):
        return set()
    with open(TAKEN_FILE, "r", encoding="utf-8", errors="ignore") as f:
        return {line.strip().lower() for line in f if line.strip()}


def _save_taken(username):
    with file_lock:
        with open(TAKEN_FILE, "a", encoding="utf-8") as f:
            f.write(username.lower() + "\n")

def _save_valid(username):
    with file_lock:
        with open(VALID_FILE, "a", encoding="utf-8") as f:
            f.write(username + "\n")

def _acquire_slot():
    global last_request_time
    with lock:
        now = time.time()
        if now < _window_until:
            time.sleep(_window_until - now)
            now = time.time()
        wait = REQUEST_DELAY - (now - last_request_time)
        if wait > 0:
            time.sleep(wait)
        last_request_time = time.time()

def _note_response(res):
    global _window_until
    remaining = res.headers.get("x-ratelimit-remaining")
    reset = res.headers.get("x-ratelimit-reset")

    if res.status_code == 429:
        try:
            delay = float(reset) if reset is not None else 5.0
        except (TypeError, ValueError):
            delay = 5.0
        with lock:
            _window_until = max(_window_until, time.time() + delay)
        return

    if remaining is not None and reset is not None:
        try:
            remaining_i = int(remaining)
            reset_f = float(reset)
        except (TypeError, ValueError):
            return
        if remaining_i <= 1:
            with lock:
                _window_until = max(_window_until, time.time() + reset_f)

def _headers_with_token():
    headers = dict(_base_headers)
    with lock:
        if _xcsrf_token and (time.time() - _token_time < TOKEN_TTL):
            headers["X-CSRF-TOKEN"] = _xcsrf_token
    return headers

def _post_with_token(headers, payload):
    global _xcsrf_token, _token_time

    res = session.post(robloxApi, json=payload, headers=headers)
    _note_response(res)

    if res.status_code == 403:
        new_token = res.headers.get("x-csrf-token")
        if new_token:
            with lock:
                _xcsrf_token = new_token
                _token_time = time.time()
            headers["X-CSRF-TOKEN"] = new_token
            _acquire_slot()
            res = session.post(robloxApi, json=payload, headers=headers)
            _note_response(res)

    return res

def _check_username(username):
    _acquire_slot()
    payload = {
        "birthday": "2003-11-08T17:00:00.000Z",
        "context": "Signup",
        "username": username,
    }
    try:
        res = _post_with_token(_headers_with_token(), payload)
        res.raise_for_status()
        data = res.json()
    except (r.exceptions.RequestException, ValueError):
        return "error"

    code = data.get("code")
    msg = (data.get("message") or "").strip()
    low = msg.lower()

    if code == 0 and msg == "Username is valid":
        return "valid"
    if code == 2 or "not appropriate" in low:
        return "inappropriate"
    if code == 1 or "taken" in low:
        return "taken"
    return "unknown"

def trySniping(username=None):
    if username is None:
        username = gen("random")
    return _check_username(username)

def _screen_batch(names, max_retries=3):
    payload = {"usernames": names, "excludeBannedUsers": False}
    last_err = None
    for attempt in range(max_retries):
        try:
            _acquire_slot()
            res = session.post(batchApi, json=payload, headers=_base_headers)
            _note_response(res)
            if res.status_code == 429:
                reset = res.headers.get("x-ratelimit-reset")
                try:
                    wait = float(reset) if reset else 5.0
                except (TypeError, ValueError):
                    wait = 5.0
                print(f"\033[38;2;217;140;0m    [429 — waiting {wait:.1f}s, retrying screen]")
                time.sleep(wait + 0.5)
                continue
            res.raise_for_status()
            taken = {u["name"].lower() for u in res.json().get("data", [])}
            for n in names:
                if n.lower() in taken:
                    _save_taken(n)
            return [n for n in names if n.lower() not in taken], None
        except r.exceptions.RequestException as e:
            last_err = e
            if attempt < max_retries - 1:
                time.sleep(2)
                continue
    return [], last_err

def run_workers(count=10, max_workers=5):
    found = False

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(trySniping) for _ in range(count)]

        for future in as_completed(futures):
            result = future.result()
            print(result)
            if result:
                found = True

    return found

def snipeLoop(loop, option, length, max_workers=5):
    if not loop or not option:
        return []

    option_map = {1: "four", 2: "five", 3: "words", 4: "random", 5: "lnb", 6: "numbers"}
    gen_type = option_map.get(option)
    if not gen_type:
        return []

    taken = _load_taken()
    candidates = []
    seen = set()
    stats = {"gen": 0, "screen_out": 0}
    attempts = 0
    max_attempts = loop * 500

    while len(candidates) < loop and attempts < max_attempts:
        remaining = loop - len(candidates)
        need = min(BATCH_SIZE, max(remaining * 25, 20))
        batch = []
        while len(batch) < need and attempts < max_attempts:
            attempts += 1
            u = gen(gen_type, length or None)
            if not u or u.lower() in taken or u in seen:
                continue
            seen.add(u)
            batch.append(u)
            stats["gen"] += 1
        survivors, err = _screen_batch(batch)
        if err:
            break
        stats["screen_out"] += len(batch) - len(survivors)
        print(f"\033[38;2;217;217;0m    batch: {len(batch)} gen -> {len(survivors)} candidates")
        for s in survivors:
            print(f"\033[38;2;217;217;0m      candidate `{s}`")
        candidates.extend(survivors)

    print(f"    generated={stats['gen']} screened_out={stats['screen_out']} candidates={len(candidates)}")

    if not candidates:
        print("\033[38;2;217;0;83m    Could not generate new names (all taken or bug)")
        return []

    candidates = candidates[:loop]

    gotUsernames = []
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(trySniping, u): u for u in candidates}
        for future in as_completed(futures):
            username = futures[future]
            try:
                result = future.result()
            except Exception as e:
                print(f"Error with {username}: {e}")
                continue

            if result == "valid":
                gotUsernames.append(username)
                _save_valid(username)
                print(f"\033[38;2;0;217;105m    `{username}` is AVAILABLE")
            elif result == "inappropriate":
                _save_taken(username)
                print(f"\033[38;2;217;140;0m    `{username}` is inappropriate")
            elif result == "taken":
                _save_taken(username)
                print(f"\033[38;2;217;0;83m    `{username}` is taken")
            else:
                print(f"\033[38;2;150;150;150m    `{username}` -> {result} (wtf)")

    return gotUsernames