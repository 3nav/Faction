import string
import random

letters = string.ascii_lowercase
numbers = string.digits
underscore = "_"

_WORD_LIST = list(set([
    "angel", "baby", "babe", "pretty", "sweet", "dream",
    "love", "dear", "doll", "cutie", "honey", "lovely",
    "fairy", "bliss", "wish", "hope", "kiss", "cherie",
    "darling", "divine", "heaven", "paradise", "serene",
    "luv", "xo", "xx", "oui", "vie", "elle", "eve",
    "ivy", "ada", "lia", "mia", "lea", "rae", "lil",
    "sol", "lua", "rio", "noa", "sky", "sea", "ash",
    "aura", "luna", "lumi", "nova", "cleo", "eden",
    "aria", "elle", "rose", "dove", "swan", "fawn",
    "muse", "poem", "poet", "opal", "jade", "iris",
    "moon", "star", "sun", "sky", "rain", "snow",
    "mist", "glow", "light", "dark", "night", "dawn",
    "dusk", "sunset", "sunrise", "midnight", "starlight",
    "moonlight", "cosmic", "solar", "lunar", "eclipse",
    "comet", "venus", "mars", "orbit", "halo", "haze",
    "cloud", "storm", "frost", "dreamy", "twilight",
    "life", "time", "word", "world", "heart", "soul",
    "mind", "hope", "wish", "memory", "future", "past",
    "moment", "story", "secret", "forever", "always",
    "never", "again", "alone", "together", "feeling",
    "echo", "fate", "luck", "truth", "faith", "peace",
    "calm", "pure", "real", "true", "rare", "free",
    "pillow", "mirror", "phone", "camera", "letter",
    "paper", "book", "rose", "flower", "ribbon", "silk",
    "velvet", "candle", "coffee", "sugar", "cherry",
    "peach", "berry", "vanilla", "crystal", "silver",
    "gold", "diamond", "pearl", "lace", "satin", "gloss",
    "vinyl", "film", "diary", "photo", "frame", "lace",
    "charm", "locket", "locket", "album", "tape",
    "ocean", "river", "lake", "island", "garden", "forest",
    "summer", "winter", "spring", "autumn", "desert",
    "valley", "meadow", "castle", "bloom", "flora",
    "fauna", "daisy", "lily", "flora", "clover",
    "maple", "willow", "birch", "fern", "moss",
    "rainy", "sunny", "breeze", "petal", "coral",
    "pearl", "dune", "wave", "tide", "shore",
    "blue", "pink", "red", "white", "black", "purple",
    "ivory", "cream", "beige", "grey", "rose", "lilac",
    "golden", "silver", "soft", "silky", "glossy",
    "faded", "pale", "vivid", "warm", "cool", "blush",
    "dior", "prada", "chanel", "gucci", "vogue", "model",
    "style", "fashion", "glam", "luxury", "icon",
    "runway", "couture", "maison", "paris", "milan",
    "chic", "gloss", "silk", "satin", "lace", "diva",
    "muse", "label", "trend", "classy", "royal",
    "one", "two", "zero", "six", "ten", "ace", "ash",
    "neo", "zen", "joy", "fun", "odd", "oddly", "low",
    "high", "up", "down", "in", "out", "on", "off",
    "by", "to", "me", "you", "my", "our", "her",
    "his", "your", "only", "just", "some", "any",
    "all", "new", "old", "last", "first", "next",
    "more", "less", "most", "ever", "once",
    "then", "now", "soon", "here", "there", "back",
    "away", "stay", "wait", "come", "go", "see",
    "hello", "goodbye", "sorry", "maybe", "still",
    "found", "lost", "young", "little", "tiny",
    "wild", "quiet", "loud", "classic", "special",
    "angelic", "forever", "again",
]))

VALID_OPTIONS = {"four", "five", "words", "random", "numbers", "lnb"}

def _ensure_letter_start(chars):
    """Swap position 0 with the first letter found, if it's a digit/underscore."""
    if chars[0] not in letters:
        for i in range(1, len(chars)):
            if chars[i] in letters:
                chars[0], chars[i] = chars[i], chars[0]
                break
    return chars

def gen(option, length=None):
    opt = option.lower()
    if opt not in VALID_OPTIONS:
        raise ValueError(f"Unknown option: {option!r}. Must be one of {sorted(VALID_OPTIONS)}")
    if opt in ("four", "five"):
        size = 4 if opt == "four" else 5
        if random.random() < 0.15:
            username = [random.choice(letters) for _ in range(size - 1)]
            username.append(random.choice(random.choice([numbers, underscore])))
            random.shuffle(username)
            _ensure_letter_start(username)
            return "".join(username)
        return "".join(random.choice(letters) for _ in range(size))
    elif opt == "words":
        word1, word2 = random.sample(_WORD_LIST, 2)
        return word1 + word2
    elif opt == "random":
        return "".join(random.choice(letters) for _ in range(8))
    elif opt == "numbers":
        return "".join(random.choice(numbers) for _ in range(4))
    elif opt == "lnb":
        if length is None or length < 2:
            raise ValueError("Length must be at least 2 for lnb")

        chars = [
            random.choice(letters),
            random.choice(numbers),
        ]
        pool = letters + numbers
        chars += [random.choice(pool) for _ in range(length - 2)]
        random.shuffle(chars)
        _ensure_letter_start(chars)
        return "".join(chars)