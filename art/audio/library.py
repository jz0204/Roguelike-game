"""Fetch just the CC0 notes used by the original score, verified against Git.
VS Chamber Orchestra: Community Edition by Sam Gossner and Simon Dalzell.
"""

import hashlib
import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

FILES = Path(__file__).resolve().parent
TEMP = Path(os.environ.get("BELL_AUDIO", "/tmp/bell/audio"))
CACHE = TEMP / "inputs"
REV = "440300901dfe9275fd84e0b7763af1f8443ae62e"
URL = "https://raw.githubusercontent.com/sgossner/VSCO-2-CE/" + REV + "/"
samples = json.loads((FILES / "manifest.json").read_text())


def correct(data, sha):
    prefix = f"blob {len(data)}\0".encode()
    return hashlib.sha1(prefix + data).hexdigest() == sha


def fetch(key):
    path, sha = samples[key]
    dest = CACHE / (key + ".wav")
    if dest.is_file() and correct(dest.read_bytes(), sha):
        return
    for attempt in range(3):
        try:
            with urlopen(URL + quote(path), timeout=50) as r:
                data = r.read()
            if not correct(data, sha):
                raise ValueError("Incorrect checksum on " + path)
            dest.write_bytes(data)
            return
        except (OSError, ValueError) as error:
            if attempt == 2:
                raise RuntimeError("Could not obtain " + key) from error


if __name__ == "__main__":
    CACHE.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(5) as pool:
        for i, _ in enumerate(pool.map(fetch, samples)):
            if i % 10 == 0:
                print("Downloaded and verified", i + 1, "of", len(samples), flush=True)
    print("Ready in", CACHE)
