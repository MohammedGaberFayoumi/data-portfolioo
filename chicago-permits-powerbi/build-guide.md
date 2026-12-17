# Build guide: the same report in Power BI Desktop

Twenty minutes on any Windows machine with Power BI Desktop (free). Every measure is in `measures.dax`; this file is the order to do things in.

## 1. Get the data

```
python scripts/load.py
```

Writes `data/fact_permits.csv`, `dim_date.csv`, `dim_permit_type.csv`, `dim_work_type.csv`, `dim_community_area.csv`.

## 2. Load it

`Get data` → `Text/CSV` → import all five files → `Transform Data`:
- `fact_permits.csv`: set `issue_date` and `applied_date` to Date, `processing_days` to Decimal, `reported_cost` and `total_fee` to Fixed Decimal, `community_area` and `ward` to Text (they are codes, not numbers).
- `dim_date.csv`: set `date` to Date, then `Add Column` → `Year = YEAR([date])`, `Month = FORMAT([date],"MMM")`, `Month Number = MONTH([date])`.
- `Close & Apply`.

## 3. Model

- `Modeling` → `New table` for the date table if you prefer DAX: `DimDate = CALENDAR(DATE(2016,1,1), DATE(2023,12,31))`, then add Year/Month columns and sort `Month` by `Month Number`.
- `Mark as date table` → `DimDate`, column `date`.
- Relationships (all single direction, one to many):

| From | To |
| --- | --- |
| DimDate[date] | FactPermits[issue_date] |
| DimPermitType[permit_type] | FactPermits[permit_type] |
| DimWorkType[work_type] | FactPermits[work_type] |
| DimCommunityArea[community_area] | FactPermits[community_area] |
| DimWard[ward] | FactPermits[ward] |

- Hide the key columns from the report view.

## 4. Measures

Paste every measure from `measures.dax` (`Modeling` → `New measure`), then set `Reported Cost (clean)` to currency with 1 decimal in billions if you want the KPI cards to read like the images.

## 5. Pages

**Page 1, Overview.** Four cards (`Total Permits`, `Reported Cost (clean)`, `Median Permit Cost`, `Average Days to Issue`), a line chart of `Total Permits` by `DimDate[date]` at month level, a column chart of `Reported Cost (clean)` by `DimDate[Year]`, a column chart of `Total Permits` by year, and a line chart of `Average Days to Issue` by year.

**Page 2, Where the money goes.** A bar chart of `Reported Cost (clean)` by `DimCommunityArea[community_area]`, top 12 by cost; a table of `Total Permits` by the same area next to it; four cards for the top-3 share, the largest area, the busiest area and cost per permit.

**Page 3, What gets built and how fast.** A bar chart of `Reported Cost (clean)` by `DimPermitType[permit_type]`; a bar chart of `Average Days to Issue` by permit type; a line chart of `Average Days to Issue` by year.

Add one slicer for `DimDate[Year]` on every page, and a text box with the data-quality note: 63 permits above $100M excluded, 17,512 with no reported cost.

## 6. Check before publishing

- The four cards on page 1 should read 339,086 / $55.6bn / $6,000 / 27.2.
- Filter to 2023: `Total Permits` 34,389 and `Average Days to Issue` 27.2.
- Filter to the Loop: `Reported Cost (clean)` $8.2bn on 27,431 permits.
