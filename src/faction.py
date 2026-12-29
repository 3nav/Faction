import os
import time
import string
import random

random_title = ''.join(random.choice(string.ascii_letters) for _ in range(15))
os.system(f"title {random_title}")

from colorama import init
from gradient import gradient
from snipe import snipeLoop
init()

LOGO = """\n
    ███████╗ █████╗  ██████╗████████╗██╗ ██████╗ ███╗   ██╗    ██████╗  ██████╗ 
    ██╔════╝██╔══██╗██╔════╝╚══██╔══╝██║██╔═══██╗████╗  ██║   ██╔════╝ ██╔════╝ 
    █████╗  ███████║██║        ██║   ██║██║   ██║██╔██╗ ██║   ██║  ███╗██║  ███╗
    ██╔══╝  ██╔══██║██║        ██║   ██║██║   ██║██║╚██╗██║   ██║   ██║██║   ██║
    ██║     ██║  ██║╚██████╗   ██║   ██║╚██████╔╝██║ ╚████║██╗╚██████╔╝╚██████╔╝
    ╚═╝     ╚═╝  ╚═╝ ╚═════╝   ╚═╝   ╚═╝ ╚═════╝ ╚═╝  ╚═══╝╚═╝ ╚═════╝  ╚═════╝ 
"""

OPTIONS = """
    ╔══════════════════════════════════════════════════════╗
    ║                 OPTIONS                              ║
    ╠══════════════════════════════════════════════════════╣
    ║   ▸ 1) 4 Letters (lowercase)                         ║
    ║   ▸ 2) 5 Letters (lowercase)                         ║
    ║   ▸ 3) Words combination                             ║
    ║   ▸ 4) Random letters                                ║
    ║   ▸ 5) Letters & Numbers combination                 ║
    ║   ▸ 6) 4 Numbers                                     ║
    ╚══════════════════════════════════════════════════════╝
"""

logoGradient = gradient((166, 98, 245), (66, 39, 97), LOGO)
optionsGradient = gradient((66, 39, 97), (166, 98, 245), OPTIONS)

def start():
    while True:
        print(logoGradient)
        print(optionsGradient)
        print("\033[38;2;217;0;83m    You can get rate-limited, so beware and try not to send a lot of requests.")

        wordLength = None

        try:
            selectOption = int(input("\033[38;2;166;98;245m    Select Option ▸ "))
        except ValueError:
            os.system("cls")
            continue

        if selectOption == 5:
            try:
                wordLength = int(input("\033[38;2;166;98;245m    Select Length ▸ "))
            except ValueError:
                os.system("cls")
                continue

        try:
            rangeBetween = int(input("\033[38;2;166;98;245m    Select Range ▸ "))
        except ValueError:
            os.system("cls")
            continue

        try:
            workers_input = input(
                "\033[38;2;166;98;245m    Select Workers (default 5) ▸ "
            ).strip()
            max_workers = int(workers_input) if workers_input else 5
            if max_workers < 1:
                max_workers = 1
        except ValueError:
            max_workers = 5

        nameTable = snipeLoop(rangeBetween, selectOption, wordLength, max_workers=max_workers)

        if len(nameTable) >= 1:
            print(f"\033[38;2;166;98;245m    Got Usernames (also saved to valid.txt)")
            for name in nameTable:
                print(f"    ▸ {name}")
            input("\033[38;2;166;98;245m    Press enter to go back.")
        else:
            print("\033[38;2;217;0;83m    No usernames got, retry in 2 seconds.")
            time.sleep(2)
        os.system("cls")


if __name__ == "__main__":
    start()