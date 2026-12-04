"""Download the UCI Online Retail II dataset and save it as one CSV.

Usage (from the project root):
    python scripts/download_data.py

Output: data/raw/online_retail_II.csv (about 95 MB, ignored by git).
Source: https://archive.ics.uci.edu/dataset/502/online+retail+ii
"""
import io
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
OUT = Path("data/raw/online_retail_II.csv")


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    print("Downloading", URL)
    with urllib.request.urlopen(URL) as resp:
        payload = resp.read()
    with zipfile.ZipFile(io.BytesIO(payload)) as zf:
        xlsx_name = [n for n in zf.namelist() if n.endswith(".xlsx")][0]
        xlsx_bytes = zf.read(xlsx_name)
    # Two sheets: 2009-2010 and 2010-2011. Read codes as text so they keep leading zeros / letters.
    sheets = pd.read_excel(
        io.BytesIO(xlsx_bytes), sheet_name=None, dtype={"Invoice": str, "StockCode": str}
    )
    df = pd.concat(sheets.values(), ignore_index=True)
    df.to_csv(OUT, index=False)
    print(f"Saved {len(df):,} rows to {OUT}")


if __name__ == "__main__":
    main()
