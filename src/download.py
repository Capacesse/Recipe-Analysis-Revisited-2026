"""Get the three data files. Each address is fixed to one version, and a checksum shows if a file has changed."""

import hashlib
import urllib.request
from pathlib import Path

DATA = Path(__file__).parent.parent / "data"
TIDYTUESDAY = "https://raw.githubusercontent.com/rfordatascience/tidytuesday/8383fa7db0259757228a67dbe7847a4df3fc64ad/data/2025/2025-09-16/"
FIRST_VERSION = "https://raw.githubusercontent.com/owlzyseyes/tastyR/dca6c11ac1aab0602ff5485dd2113f60433c94af/data-raw/"

FILES = {
    # The two files that the group used
    "all_recipes.csv": (TIDYTUESDAY + "all_recipes.csv", "6749502d28c20e576842f00bea09462ad07ae60ae33a9db476437b95bbb60a2a"),
    "cuisines.csv": (TIDYTUESDAY + "cuisines.csv", "1c6ad8020a0cf4db53fcd45ae9663e40f6680781ba8896c8eb3e722babca00e8"),
    # The author's first version of 28 July 2025. It still has the full number of ratings for half of the recipes.
    "first_version.csv": (FIRST_VERSION + "allrecipes.csv", "1b5475a93f6553e7fd87728bca0fa6aa9633a068f81903a149b2d88df7f08359"),
}


def download():
    DATA.mkdir(exist_ok=True)
    for name, (address, checksum) in FILES.items():
        path = DATA / name
        if not path.exists():
            with urllib.request.urlopen(address, timeout=60) as answer:
                path.write_bytes(answer.read())
        if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
            raise ValueError(f"{name} is not the expected file. Delete it from the data folder and try again.")
    return DATA
