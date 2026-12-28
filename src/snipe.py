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

# shared state
session = r.Session()

_xcsrf_token = None
_token_time = 0
TOKEN_TTL = 60 * 20

last_request_time = 0
REQUEST_DELAY = 0.25
BATCH_SIZE = 100

lock = threading.Lock()
file_lock = threading.Lock()
_window_until = 0.0

_base_headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Content-Type": "application/json;charset=UTF-8",
}


# ---------- file helpers ----------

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


# ---------- rate limiting ----------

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


# ---------- request helpers ----------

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
        return data.get("code") == 0 and data.get("message") == "Username is valid"
    except r.exceptions.RequestException:
        return False


def trySniping(username=None):
    if username is None:
        username = gen("random")
    return _check_username(username)


# ---------- batch screening ----------

def _screen_batch(names):
    payload = {"usernames": names, "excludeBannedUsers": False}
    try:
        _acquire_slot()
        res = session.post(batchApi, json=payload, headers=_base_headers)
        _note_response(res)
        res.raise_for_status()
        taken = {u["name"].lower() for u in res.json().get("data", [])}
        return [n for n in names if n.lower() not in taken]
    except r.exceptions.RequestException:
        return names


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


# ---------- main loop ----------

def snipeLoop(loop, option, length, max_workers=5):
    if not loop or not option:
        return []

    option_map = {
        1: "four",
        2: "five",
        3: "words",
        4: "random",
        5: "lnb",
        6: "numbers",
    }

    gen_type = option_map.get(option)
    if not gen_type:
        return []

    taken = _load_taken()

    usernames = set()
    attempts = 0
    max_attempts = loop * 20

    while len(usernames) < loop and attempts < max_attempts:
        attempts += 1
        username = gen(gen_type, length or None)
        if not username:
            continue
        if username.lower() in taken:
            continue
        if username in usernames:
            continue

        print(f"\033[38;2;217;217;0m    Queued `{username}`")
        usernames.add(username)

    if not usernames:
        print("\033[38;2;217;0;83m    Could not generate new names (all in taken.txt?)")
        return []

    usernames = list(usernames)

    # Stage 1: batch screening
    candidates = []
    for i in range(0, len(usernames), BATCH_SIZE):
        chunk = usernames[i:i + BATCH_SIZE]
        candidates.extend(_screen_batch(chunk))

    gotUsernames = []

    # Stage 2: per-name validation
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(trySniping, u): u for u in candidates}

        for future in as_completed(futures):
            username = futures[future]
            try:
                result = future.result()
                if result:
                    gotUsernames.append(username)
                    _save_valid(username)
                    print(f"\033[38;2;0;217;105m    `{username}` is AVAILABLE")
                else:
                    _save_taken(username)
                    print(f"\033[38;2;217;0;83m    `{username}` is taken")

            except Exception as e:
                print(f"Error with {username}: {e}")

    return gotUsernames