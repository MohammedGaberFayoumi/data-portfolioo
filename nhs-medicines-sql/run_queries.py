"""Run every query in queries/ and write one CSV per query into results/.

Usage:
    python load.py          # once, builds medicines.db
    python run_queries.py   # runs the queries and writes results/
"""
import csv
import pathlib
import sqlite3

ROOT = pathlib.Path(__file__).parent
DB = ROOT / "medicines.db"
OUT = ROOT / "results"

con = sqlite3.connect(DB)
OUT.mkdir(exist_ok=True)

for path in sorted((ROOT / "queries").glob("*.sql")):
    cur = con.execute(path.read_text())
    header = [d[0] for d in cur.description]
    rows = cur.fetchall()
    target = OUT / (path.stem + ".csv")
    with target.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(header)
        writer.writerows(rows)
    print(f"{target.name:28s} {len(rows):3d} rows")
con.close()
