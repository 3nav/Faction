import string
import random

letters = string.ascii_letters.lower()
numbers = string.digits
underscore = "_"

_WORD_LIST = [
    "angel", "baby", "pretty", "sweet", "dream", "love",
    "lucky", "magic", "heaven", "cloud", "moon", "star",
    "sun", "sky", "rain", "snow", "mist", "glow",
    "light", "dark", "night", "dawn", "dusk", "sunset",
    "sunrise", "midnight", "starlight", "moonlight",
    "life", "time", "word", "world", "heart", "soul",
    "mind", "hope", "wish", "memory", "future", "past",
    "moment", "story", "secret", "forever",
    "always", "never", "again", "alone", "together",
    "pillow", "mirror", "phone", "camera", "letter",
    "paper", "book", "rose", "flower", "ribbon", "silk",
    "velvet", "candle", "coffee", "sugar", "honey",
    "cherry", "peach", "berry", "vanilla", "crystal",
    "silver", "gold", "diamond", "pearl",
    "ocean", "river", "lake", "island", "garden", "forest",
    "summer", "winter", "spring", "autumn", "desert",
    "valley", "meadow", "paradise", "castle",
    "city", "street", "home", "house",
    "wild", "free", "lost", "young", "real", "true",
    "soft", "calm", "quiet", "loud", "lovely",
    "golden", "blue", "pink", "red", "white", "black",
    "purple", "classic", "rare", "special",
    "little", "tiny", "big",
    "dior", "prada", "chanel", "gucci", "vogue", "model",
    "style", "fashion", "glam", "luxury", "icon",
    "angelic",
    "last", "first", "new", "old", "next",
    "found", "only", "just", "your",
    "my", "one", "two", "zero",
    "hello", "goodbye", "sorry", "maybe",
    "still", "back", "away",
]


def gen(option, length=None):
    opt = option.lower()

    if opt in ("four", "five"):
        size = 4 if opt == "four" else 5

        # Most of the time just letters; occasionally inject one extra char.
        if random.random() < 0.15:
            username = list(random.choice(letters) for _ in range(size - 1))
            username.append(random.choice(random.choice([numbers, underscore])))
            random.shuffle(username)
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
        return "".join(chars)

    return None