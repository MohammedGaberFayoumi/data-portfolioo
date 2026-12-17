"""Download Chicago building permits and shape them into the star schema.

Usage:
    python load.py

Writes data/fact_permits.csv and one CSV per dimension into data/.
Source: City of Chicago, "Building Permits" (data.cityofchicago.org, ydr8-5enu),
public open data, no key required. Only permits issued 2016-01-01 to 2023-12-31
are pulled, which is what the report covers.
"""
import csv
import io
import pathlib
import urllib.parse
import urllib.request

BASE = "https://data.cityofchicago.org/resource/ydr8-5enu.csv"
OUT = pathlib.Path(__file__).resolve().parent.parent / "data"
FIELDS = ("id,permit_type,review_type,application_start_date,issue_date,processing_time,"
          "work_type,reported_cost,total_fee,community_area,ward,street_name")
WHERE = "issue_date >= '2016-01-01T00:00:00' AND issue_date < '2024-01-01T00:00:00'"
STEP = 50000


def pull():
    rows, offset = [], 0
    while True:
        query = urllib.parse.urlencode({"$select": FIELDS, "$where": WHERE,
                                        "$order": "issue_date", "$limit": STEP,
                                        "$offset": offset})
        with urllib.request.urlopen(f"{BASE}?{query}", timeout=180) as response:
            batch = list(csv.reader(io.StringIO(response.read().decode("utf-8"))))
        if not batch:
            break
        header, batch = batch[0], batch[1:]
        rows.extend(batch)
        print(f"  {len(rows):,} rows")
        if len(batch) < STEP:
            break
        offset += STEP
    return header, rows


def main() -> None:
    OUT.mkdir(exist_ok=True)
    header, rows = pull()
    index = {name: i for i, name in enumerate(header)}
    fact, areas, types, works, dates = [], {}, {}, {}, {}

    for r in rows:
        issued = r[index["issue_date"]][:10]
        if not issued:
            continue
        area_no = r[index["community_area"]]
        areas[area_no] = area_no
        types[r[index["permit_type"]]] = True
        works[r[index["work_type"]]] = True
        dates[issued] = True
        fact.append([
            r[index["id"]], r[index["permit_type"]], r[index["work_type"]],
            area_no, r[index["ward"]], issued,
            r[index["application_start_date"]][:10], r[index["processing_time"]],
            r[index["reported_cost"]], r[index["total_fee"]], r[index["street_name"]],
        ])

    def write(name, header_row, data):
        with (OUT / name).open("w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(header_row)
            w.writerows(data)

    write("fact_permits.csv",
          ["permit_id", "permit_type", "work_type", "community_area", "ward", "issue_date",
           "applied_date", "processing_days", "reported_cost", "total_fee", "street"],
          fact)
    write("dim_date.csv", ["date"], [[d] for d in sorted(dates)])
    write("dim_permit_type.csv", ["permit_type"], [[t] for t in sorted(types)])
    write("dim_work_type.csv", ["work_type"], [[w] for w in sorted(works)])
    write("dim_community_area.csv", ["community_area"], [[a] for a in sorted(areas)])
    print(f"fact rows: {len(fact):,}")


if __name__ == "__main__":
    main()
