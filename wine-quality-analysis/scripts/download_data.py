"""Download the UCI Wine Quality dataset and save the two CSV files.

Usage (from the project root):
    python scripts/download_data.py

Outputs: data/raw/winequality-red.csv and data/raw/winequality-white.csv (ignored by git).
Source: https://archive.ics.uci.edu/dataset/186/wine+quality
"""
import io
import urllib.request
import zipfile
from pathlib import Path

URL = "https://archive.ics.uci.edu/static/public/186/wine+quality.zip"
OUT_DIR = Path("data/raw")
FILES = ["winequality-red.csv", "winequality-white.csv"]


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print("Downloading", URL)
    with urllib.request.urlopen(URL) as resp:
        payload = resp.read()
    with zipfile.ZipFile(io.BytesIO(payload)) as zf:
        for name in FILES:
            target = OUT_DIR / name
            target.write_bytes(zf.read(name))
            print(f"Saved {target}")


if __name__ == "__main__":
    main()
