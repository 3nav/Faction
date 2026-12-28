from colorama import init


def gradient(rgb1, rgb2, text):
    """
    Returns the given text with a smooth RGB gradient applied across it.
    """
    r1, g1, b1 = rgb1
    r2, g2, b2 = rgb2

    visible_len = len(text.replace("\n", ""))
    if visible_len == 0:
        return text

    parts = []
    index = 0
    denom = max(visible_len - 1, 1)

    for char in text:
        if char == "\n":
            parts.append("\n")
            continue

        t = index / denom
        r = int(r1 + (r2 - r1) * t)
        g = int(g1 + (g2 - g1) * t)
        b = int(b1 + (b2 - b1) * t)

        parts.append(f"\033[38;2;{r};{g};{b}m{char}")
        index += 1

    parts.append("\033[0m")
    return "".join(parts)