"""Download the UCI Bank Marketing dataset (bank-additional-full.csv).

Usage (from the project root):
    python scripts/download_data.py

Output: data/raw/bank-additional-full.csv (about 5.8 MB, ignored by git).
Source: https://archive.ics.uci.edu/dataset/222/bank+marketing
"""
import io
import urllib.request
import zipfile
from pathlib import Path

URL = "https://archive.ics.uci.edu/static/public/222/bank+marketing.zip"
OUT = Path("data/raw/bank-additional-full.csv")


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    print("Downloading", URL)
    with urllib.request.urlopen(URL) as resp:
        outer = zipfile.ZipFile(io.BytesIO(resp.read()))
    inner = zipfile.ZipFile(io.BytesIO(outer.read("bank-additional.zip")))
    name = [n for n in inner.namelist() if n.endswith("bank-additional-full.csv")][0]
    OUT.write_bytes(inner.read(name))
    print("Saved", OUT)


if __name__ == "__main__":
    main()
