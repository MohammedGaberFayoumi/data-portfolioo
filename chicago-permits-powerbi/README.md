# Chicago construction: fewer permits, the same money, slower approvals

A Power BI report on eight years of Chicago building permits: where construction money goes, what kind of work it pays for, and how long the city takes to say yes. Built as a star-schema model with DAX measures, and shown here as three report pages.

> **What you are looking at:** the three pages below are images rendered from the model and measures in this repository, not screenshots of a report file. The `.pbix` is not included, because Power BI Desktop runs on Windows only; the last section shows how to rebuild it in about 20 minutes.

| | | |
| --- | --- | --- |
| **339,086** | **$55.6bn** | **27.2 days** |
| permits issued 2016–2023 | reported construction cost | average time to issue a permit in 2023, up from 16.7 in 2016 |

![Overview page](images/01_overview.png)

## The data

City of Chicago **Building Permits**, published on the city's open data portal (\`data.cityofchicago.org\`, dataset \`ydr8-5enu\`), public and free to use. One row per permit: the type of work, the community area and ward, the dates it was applied for and issued, the reported cost, the fees paid and how many days the city took.

- Period: 1 January 2016 to 31 December 2023, **339,086 permits** (from 855,516 rows in the full file, filtered by issue date).
- Not committed here: \`scripts/load.py\` pulls the same rows from the portal and writes the model tables, so nothing in this repository is a stale copy.

## The model

One fact table and five dimensions, which is what makes the DAX time intelligence work:

| Table | Grain | Key columns |
| --- | --- | --- |
| \`FactPermits\` | one row per permit | permit_id, issue_date, processing_days, reported_cost, total_fee |
| \`DimDate\` | one row per day, marked as date table | Date, Year, Month, Quarter |
| \`DimPermitType\` | one row per permit type | permit_type (9 values) |
| \`DimWorkType\` | one row per work type | work_type |
| \`DimCommunityArea\` | one row per community area | community_area (79 values, including blank) |
| \`DimWard\` | one row per ward | ward |

Relationships are one-to-many from each dimension to \`FactPermits\`, single direction. \`DimDate[Date]\` to \`FactPermits[issue_date]\` is the active date relationship, and it is why \`SAMEPERIODLASTYEAR\` works without any date arithmetic in the measures.

## The measures

\`measures.dax\` holds every measure with a comment. The four that carry the report:

\`\`\`DAX
Reported Cost (clean) =
CALCULATE (
 [Reported Cost],
 FILTER ( FactPermits, FactPermits[reported_cost] <= 100000000 )
)

Permits YoY % =
VAR Current = [Total Permits]
VAR Prior = [Permits LY]
RETURN DIVIDE ( Current - Prior, Prior )

Cumulative Area Cost % =
VAR ThisRank = [Area Cost Rank]
VAR RunningTotal =
 SUMX (
 FILTER ( ALLSELECTED ( DimCommunityArea[community_area] ), [Area Cost Rank] <= ThisRank ),
 [Reported Cost (clean)]
 )
RETURN DIVIDE ( RunningTotal, CALCULATE ( [Reported Cost (clean)], ALLSELECTED () ) )
\`\`\`

## What the three pages show

**Page 1, overview.** Permits per month and per year, reported cost per year, and the average days to issue. The shape is a falling line of permits from 2019 and a cost line that holds near $7bn a year.

**Page 2, where the money goes.** Reported cost by community area against the number of permits in the same area, so the difference between volume and value is visible in one glance.

![Where the money goes](images/02_where.png)

**Page 3, what gets built and how fast.** Cost by permit type next to average approval days by type, with the year-by-year trend underneath.

![Types and speed](images/03_types_speed.png)

## What the numbers say

1. **Permit volume fell 29% between 2019 and 2023**, from 48,540 to 34,389. The break is 2020: 2016 to 2019 was flat at 46,000–48,500 a year, and it has not recovered.
2. **The money did not fall with it.** Reported cost went from $7.71bn in 2016 to $6.64bn in 2023, with a COVID dip to $5.90bn in 2020. Fewer, larger projects.
3. **Renovation carries the money.** Alteration and renovation is 47% of reported cost on 20% of permits; new construction is 37% of cost on 4% of permits. Most permits are small: the median one reports $6,000.
4. **Three areas take 44% of the money.** Near West Side $8.2bn, the Loop $8.2bn and Near North Side $8.0bn. The Loop issues the most permits (27,431) but at an average of $298k each, so volume and value are not the same map.
5. **Approval got 63% slower.** Average days to issue rose from 16.7 in 2016 to 27.2 in 2023, and it rose in six of the seven years. Signs are the slowest type at 100 days; new construction averages 46.7 and express permits 6.
6. **The cost column needs care.** 63 permits report more than $100M each and carry $14.9bn, 21% of the published total, including one Clark Street renovation reporting exactly $1bn and several "easy permit" records in the hundreds of millions. They are excluded from the headline measure, and a further 17,512 permits report no cost or zero.

## What I'd look at next

- **Hold the permit mix fixed.** Days to issue went from 16.7 to 27.2, but the mix of work also changed over eight years, and some types are far slower than others. Re-weighting each year to the 2016 permit-type mix would show how much of the 63% is process and how much is a different mix of work, and the model already has the type dimension for it.
- **Put the $100M rule on a control.** 63 records carry $14.9bn, 21% of the published cost, and the report leaves them out by rule. A toggle between the clean and the raw total would show exactly what the rule removes, and the $1bn Clark Street renovation could then be checked against the city's own permit record before anyone calls it an entry error.
- **Deflate the cost line.** $7.71bn in 2016 and $6.64bn in 2023 are nominal dollars. A CPI series from the Bureau of Labor Statistics would turn the flat line into a real-terms fall or rise, and that changes what the page is saying.
- **Add percentiles beside the mean.** The median permit reports $6,000, while the headline is $55.6bn across 339,086 permits. A median and a 90th-percentile measure would show how much of the total comes from a few large projects, and the fact table is already there for it.
- **Look for unit counts in the portal.** The residential unit field is empty in this export, which is why the report cannot say how much housing was permitted. The same dataset's API may carry it under another field, and that is worth checking before accepting the gap.

## Limitations

- **Reported cost is self-reported** by the applicant and not validated by the city. It is not contract value, and it is not what was actually built.
- **The cost outliers are real records, not typos I can fix.** The $100M cut is a stated rule, not a correction: \`Reported Cost\` keeps the raw total so the difference is always visible.
- **No inflation adjustment.** $7.7bn in 2016 and $6.6bn in 2023 are nominal dollars.
- **2016 to 2023 only.** The portal holds permits back to 2006 and up to today; a wider window would change the level, not the direction.
- **Community area is the permit's filed area**, and a small number of permits have none, so they drop out of page 2.
- **Days to issue is calendar days**, and a same-day permit is 0, which pulls the average down for express types.
- **No building or unit counts.** The residential unit field is empty in the export, so this report cannot say how much housing was added.

## Opening it without Power BI Desktop

The report is built in Power BI Desktop, which runs on Windows only. Everything needed to rebuild it is here, and it takes about 20 minutes:

1. \`python scripts/load.py\` writes \`data/fact_permits.csv\` and the five dimension CSVs.
2. Follow \`build-guide.md\`: import the six tables, create the relationships, mark \`DimDate\` as the date table, paste the measures from \`measures.dax\`, and lay out the three pages with the visual list given.
3. The page images in \`images/\` are rendered from the same model and the same measure definitions, so the numbers match what the report shows; they are not a screenshot of a \`.pbix\`.

The \`.pbix\` is not in this repository because it cannot be produced outside Power BI Desktop.

## Repository layout

\`\`\`
chicago-permits-powerbi/
├── README.md
├── measures.dax # every DAX measure, commented
├── build-guide.md # rebuild the report in Power BI Desktop, step by step
├── scripts/
│ └── load.py # pulls the permits and writes the model tables
└── images/ # the three report pages
\`\`\`

## Tools

Power BI Desktop (star schema, DAX, time intelligence), Python for the data pull, and the City of Chicago open data API.
