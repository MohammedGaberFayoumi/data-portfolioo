"""Build medicines.db from the published NHS secondary care medicines files.

Usage:
    python load.py

Downloads the 24 finalised monthly SCMD files from April 2024 to March 2026
from the NHSBSA Open Data Portal, de-duplicates each month, and loads them into
SQLite as one table, `scmd`, with the same column names as the published files.

Source: NHS Business Services Authority, "Finalised Secondary Care Medicines
Data (SCMD) with indicative price", Open Government Licence 3.0.

The December 2025 file is published with every row twice (641,306 rows, 320,653
duplicated month/trust/drug keys). Loaded as-is it doubles that month, so the
loader keeps one row per (ym, trust, vmp_code, qty, cost) key.
"""
import csv
import json
import pathlib
import sqlite3
import urllib.request

ROOT = pathlib.Path(__file__).parent
DATA = ROOT / "data"
DB = ROOT / "medicines.db"
API = ("https://opendata.nhsbsa.net/api/3/action/package_show"
       "?id=finalised-secondary-care-medicines-data-scmd-with-indicative-price")
FIRST, LAST = "SCMD_FINAL_202404", "SCMD_FINAL_202603"

SCHEMA = """
CREATE TABLE scmd (
    ym       TEXT,   -- YEAR_MONTH, e.g. 202512
    trust    TEXT,   -- ODS_CODE of the NHS provider organisation
    vmp_code TEXT,   -- VMP_SNOMED_CODE
    drug     TEXT,   -- VMP_PRODUCT_NAME
    unit     TEXT,   -- UNIT_OF_MEASURE_NAME
    qty      REAL,   -- TOTAL_QUANITY_IN_VMP_UNIT (spelling as published)
    cost     REAL    -- INDICATIVE_COST in GBP
);
"""


def months():
    with urllib.request.urlopen(API, timeout=60) as fh:
        payload = json.load(fh)
    picked = [(r["name"], r["url"]) for r in payload["result"]["resources"]
              if FIRST <= r["name"] <= LAST]
    return sorted(picked)


def main() -> None:
    DATA.mkdir(exist_ok=True)
    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(DB)
    con.executescript(SCHEMA)
    con.execute("PRAGMA journal_mode = MEMORY")
    con.execute("PRAGMA synchronous = OFF")

    for name, url in months():
        path = DATA / f"{name}.csv"
        if not path.exists():
            print(f"downloading {name}")
            urllib.request.urlretrieve(url, path)
        seen = set()
        rows = []
        with path.open(encoding="utf-8-sig", newline="") as fh:
            reader = csv.reader(fh)
            next(reader)
            for r in reader:
                if len(r) != 8:
                    continue
                key = (r[0], r[1], r[2], r[6], r[7])
                if key in seen:
                    continue
                seen.add(key)
                qty = float(r[6]) if r[6] not in ("", ".") else None
                cost = float(r[7]) if r[7] not in ("", ".") else None
                rows.append((r[0], r[1], r[2], r[3], r[5], qty, cost))
        con.executemany("INSERT INTO scmd VALUES (?,?,?,?,?,?,?)", rows)
        print(f"{name:18s} {len(rows):7d} rows")
    con.executescript("""
        CREATE INDEX ix_scmd_ym    ON scmd(ym);
        CREATE INDEX ix_scmd_trust ON scmd(trust);
        CREATE INDEX ix_scmd_drug  ON scmd(drug);
    """)
    con.commit()
    total = con.execute("SELECT COUNT(*) FROM scmd").fetchone()[0]
    con.close()
    print(f"done: {total:,} rows in {DB.name}")


if __name__ == "__main__":
    main()
