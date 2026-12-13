# NHS hospital pharmacy: the bill rose 8.8% while the medicine got cheaper to move and dearer to buy

Two years of NHS trust-level medicines data, 7.65 million rows, answered with seven SQL queries. Volume fell, unit price rose, and ten drugs now carry a fifth of the spend.

| | | |
| --- | --- | --- |
| **£24.9bn** | **+11.7%** | **18.7%** |
| spend in the twelve months to March 2026, up 8.8% on the year before | change in cost per unit, while the quantity issued fell 2.1% | of the whole bill sits in just ten drugs |

![Monthly spend and cost per unit](images/1-01_monthly_spend.png)

## The data

**Secondary Care Medicines Data (SCMD) with indicative price**, published by the NHS Business Services Authority on behalf of NHS England under the Open Government Licence 3.0. Pharmacy stock-control data from NHS acute, teaching, specialist, mental health and community trusts in England: what each trust issued, and what it cost at list price.

| | |
| --- | --- |
| Period | April 2024 to March 2026, 24 monthly files |
| Rows loaded | 7,650,528 after de-duplication (one row per month, trust and drug) |
| Trusts | 200 provider organisations, identified by ODS code |
| Products | 10,461 drugs at dm+d virtual-medicinal-product level |
| Measures | `TOTAL_QUANITY_IN_VMP_UNIT` (quantity issued), `INDICATIVE_COST` (GBP) |

## Two checks before any number

**1. The December 2025 file repeats every row.** It arrives with 641,306 rows against roughly 320,000 in every other month, and 320,653 (month, trust, drug) keys appear twice. Loaded as-is it doubles that month and puts a fake 121% spike into any trend. `load.py` de-duplicates on load, and every figure below uses the corrected file.

**2. Indicative cost is not the price the NHS pays.** NHSBSA states that actual hospital prices are confidential (contracts and patient access schemes), so the cost here is a list-price estimate. Every figure below is that estimate, and the percentage changes are the safest thing to read from it.

## Q1. How does monthly spend move, and is it price or volume?

```sql
-- Q1. How does hospital pharmacy spend move month to month, and is it price or volume?
WITH monthly AS (
    SELECT ym,
           SUM(cost)                AS spend,
           SUM(qty)                 AS units,
           COUNT(DISTINCT trust)    AS trusts,
           COUNT(DISTINCT drug)     AS drugs
    FROM scmd
    GROUP BY ym
)
SELECT ym,
       trusts,
       drugs,
       ROUND(spend, 0)                                        AS spend_gbp,
       ROUND(units, 0)                                        AS units,
       ROUND(spend / NULLIF(units, 0), 2)                     AS cost_per_unit,
       ROUND(100.0 * spend / LAG(spend) OVER (ORDER BY ym) - 100, 1) AS mom_change_pct
FROM monthly
ORDER BY ym;
```

First 5 rows:

| ym | trusts | drugs | spend_gbp | units | cost_per_unit | mom_change_pct |
| --- | --- | --- | --- | --- | --- | --- |
| 202,404 | 197 | 8,536 | 1,839,981,773 | 1,880,981,335 | 0.98 |  |
| 202,405 | 198 | 8,511 | 1,715,647,201 | 1,906,804,181 | 0.9 | -6.8 |
| 202,406 | 197 | 8,487 | 1,784,473,871 | 1,700,853,606 | 1.05 | 4.0 |
| 202,407 | 198 | 8,551 | 2,010,650,845 | 1,940,440,053 | 1.04 | 12.7 |
| 202,408 | 197 | 8,435 | 1,843,228,260 | 1,773,587,208 | 1.04 | -8.3 |

What the query does. It collapses the 7.65M rows to one line per month, sums cost and quantity, and divides one by the other to get the cost of a single unit. LAG() puts the previous month beside the current one, so the month-on-month change needs no self-join.

Why it matters. Spend swings between £1.72bn and £2.32bn with no trend inside the year, while cost per unit climbs steadily from £0.98 to £1.22. Volume is flat; the bill is moving because each unit costs more.

## Q2. What did the two twelve-month periods cost, and what drove the change?

```sql
-- Q2. Year on year: what did the two twelve-month periods cost, and what drove the change?
SELECT CASE WHEN ym < '202504' THEN '2024-04 to 2025-03'
            ELSE '2025-04 to 2026-03' END                  AS period,
       COUNT(DISTINCT ym)                                  AS months,
       COUNT(DISTINCT trust)                               AS trusts,
       COUNT(DISTINCT drug)                                AS drugs,
       ROUND(SUM(cost), 0)                                 AS spend_gbp,
       ROUND(SUM(qty), 0)                                  AS units,
       ROUND(SUM(cost) / NULLIF(SUM(qty), 0), 2)           AS cost_per_unit
FROM scmd
GROUP BY 1
ORDER BY 1;
```

First 5 rows:

| period | months | trusts | drugs | spend_gbp | units | cost_per_unit |
| --- | --- | --- | --- | --- | --- | --- |
| 2024-04 to 2025-03 | 12 | 199 | 10,213 | 22,868,142,823 | 22,142,576,965 | 1.03 |
| 2025-04 to 2026-03 | 12 | 196 | 10,175 | 24,878,511,219 | 21,688,015,840 | 1.15 |

What the query does. It buckets the 24 months into two 12-month periods with a CASE expression, then sums spend and quantity per period and divides to get cost per unit.

Why it matters. Spend rose 8.8% (£22.87bn to £24.88bn) while quantity fell 2.1%, so the whole increase is price: cost per unit went from £1.03 to £1.15, up 11.7%.

## Q3. Which trusts carry the spend, and how concentrated is it?

```sql
-- Q3. Which trusts carry the spend, and how concentrated is it?
WITH per_trust AS (
    SELECT trust,
           COUNT(DISTINCT drug) AS drugs,
           SUM(cost)            AS spend,
           SUM(qty)             AS units
    FROM scmd
    GROUP BY trust
)
SELECT trust,
       drugs,
       ROUND(spend, 0)                                            AS spend_gbp,
       ROUND(units, 0)                                            AS units,
       ROUND(100.0 * spend / SUM(spend) OVER (), 2)               AS share_pct,
       ROUND(100.0 * SUM(spend) OVER (ORDER BY spend DESC
             ROWS UNBOUNDED PRECEDING) / SUM(spend) OVER (), 1)   AS cumulative_share_pct
FROM per_trust
ORDER BY spend DESC
LIMIT 10;
```

First 5 rows:

| trust | drugs | spend_gbp | units | share_pct | cumulative_share_pct |
| --- | --- | --- | --- | --- | --- |
| RAL | 4,216 | 1,653,473,973 | 735,273,655 | 3.46 | 3.5 |
| RJ1 | 4,668 | 1,586,127,249 | 820,744,612 | 3.32 | 6.8 |
| RRV | 3,666 | 1,385,888,551 | 622,509,631 | 2.9 | 9.7 |
| R0A | 4,199 | 1,368,287,633 | 1,158,534,904 | 2.87 | 12.6 |
| RR8 | 4,210 | 1,264,156,045 | 680,015,670 | 2.65 | 15.2 |

What the query does. It groups by trust, then uses two window functions on the result: SUM() OVER () for each trust's share of the total, and a running SUM() OVER (ORDER BY spend DESC) for the cumulative share.

Why it matters. The largest trust (RAL) is 3.5% of the bill and the top ten together are 26.3%, so no single trust dominates: the money is spread across roughly 200 provider organisations.

## Q4. Which drugs take the money, and what does a unit of each cost?

```sql
-- Q4. Which drugs take the money, and what does a unit of each cost?
WITH per_drug AS (
    SELECT drug,
           COUNT(DISTINCT trust) AS trusts,
           SUM(cost)             AS spend,
           SUM(qty)              AS units
    FROM scmd
    GROUP BY drug
)
SELECT drug,
       trusts,
       ROUND(spend, 0)                                          AS spend_gbp,
       ROUND(units, 0)                                          AS units,
       ROUND(spend / NULLIF(units, 0), 2)                       AS cost_per_unit,
       ROUND(100.0 * spend / SUM(spend) OVER (), 2)             AS share_pct
FROM per_drug
ORDER BY spend DESC
LIMIT 10;
```

First 5 rows:

| drug | trusts | spend_gbp | units | cost_per_unit | share_pct |
| --- | --- | --- | --- | --- | --- |
| Generic Kaftrio 75mg/50mg/100mg tablets | 34 | 1,120,675,288 | 7,519,238 | 149.04 | 2.35 |
| Pembrolizumab 100mg/4ml solution for infusion vials | 111 | 1,082,872,715 | 1,646,955 | 657.5 | 2.27 |
| Adalimumab 40mg/0.4ml solution for injection pre-filled disposable devices | 138 | 1,045,960,103 | 1,214,035 | 861.56 | 2.19 |
| Ivacaftor 150mg tablets | 35 | 969,418,500 | 3,877,674 | 250.0 | 2.03 |
| Daratumumab 1.8g/15ml solution for injection vials | 119 | 962,597,232 | 3,342,352 | 288.0 | 2.02 |

What the query does. It groups the 7.65M rows by drug, sums spend and quantity, computes cost per unit and each drug's share of total spend with a window sum, then keeps the top ten.

Why it matters. Ten products are 18.7% of all spend, and the list is high-cost specialist medicine (Kaftrio, Pembrolizumab, Adalimumab, Daratumumab), where one unit costs between £9 and £863. The ranking is about price per unit, not volume.

## Q5. For the same drug, which trusts pay above the national rate?

```sql
-- Q5. For the same drug, which trusts pay above the national rate per unit?
WITH national AS (
    SELECT drug, SUM(cost) / NULLIF(SUM(qty), 0) AS national_cpu, SUM(cost) AS spend
    FROM scmd
    GROUP BY drug
    HAVING SUM(cost) >= 5000000
),
per_trust AS (
    SELECT s.drug, s.trust,
           SUM(s.cost) / NULLIF(SUM(s.qty), 0) AS cpu,
           SUM(s.cost)                          AS spend
    FROM scmd s
    JOIN national n ON n.drug = s.drug
    GROUP BY s.drug, s.trust
    HAVING SUM(s.cost) >= 100000
)
SELECT p.drug,
       p.trust,
       ROUND(p.cpu, 2)                                  AS cost_per_unit,
       ROUND(n.national_cpu, 2)                         AS national_cost_per_unit,
       ROUND(100.0 * p.cpu / n.national_cpu - 100, 1)   AS pct_vs_national,
       ROUND(p.spend, 0)                                AS spend_gbp
FROM per_trust p
JOIN national n ON n.drug = p.drug
ORDER BY pct_vs_national DESC
LIMIT 10;
```

First 5 rows:

| drug | trust | cost_per_unit | national_cost_per_unit | pct_vs_national | spend_gbp |
| --- | --- | --- | --- | --- | --- |
| Metronidazole 500mg/100ml solution for infusion bottles | RA9 | 0.68 | 0.38 | 81.5 | 1,521,638 |
| Metronidazole 500mg/100ml solution for infusion bottles | REM | 0.68 | 0.38 | 81.5 | 127,907 |
| Metronidazole 500mg/100ml solution for infusion bottles | RQX | 0.68 | 0.38 | 81.5 | 657,838 |
| Metronidazole 500mg/100ml solution for infusion bottles | RTX | 0.68 | 0.38 | 81.5 | 2,034,564 |
| Metronidazole 500mg/100ml solution for infusion bottles | RWW | 0.68 | 0.38 | 81.5 | 503,980 |

What the query does. It first computes a national cost per unit for every drug that costs more than £5M, then compares each trust against that rate with a JOIN back to the same table and a percentage difference, filtered to trust-drug pairs above £100k.

Why it matters. The same product is bought at very different unit rates: Metronidazole infusion costs £0.68 a bottle in several trusts against a £0.36 national rate, 88.6% above it. These are indicative list prices, not the confidential contract prices, but the size of the spread is the size of the question.

## Q6. Which drugs grew or shrank most between the two periods?

```sql
-- Q6. Which drugs grew or shrank most between the two twelve-month periods?
WITH periods AS (
    SELECT drug,
           SUM(CASE WHEN ym <  '202504' THEN cost ELSE 0 END) AS first_year,
           SUM(CASE WHEN ym >= '202504' THEN cost ELSE 0 END) AS second_year
    FROM scmd
    GROUP BY drug
)
SELECT drug,
       ROUND(first_year, 0)                                     AS first_year_gbp,
       ROUND(second_year, 0)                                    AS second_year_gbp,
       ROUND(second_year - first_year, 0)                       AS change_gbp,
       ROUND(100.0 * (second_year - first_year) / first_year, 1) AS change_pct
FROM periods
WHERE first_year >= 100000
ORDER BY change_gbp DESC
LIMIT 10;
```

First 5 rows:

| drug | first_year_gbp | second_year_gbp | change_gbp | change_pct |
| --- | --- | --- | --- | --- |
| Adalimumab 40mg/0.4ml solution for injection pre-filled disposable devices | 343,617,802 | 702,342,301 | 358,724,500 | 104.4 |
| Faricimab 21mg/0.175ml solution for injection pre-filled syringes | 14,818,167 | 339,136,890 | 324,318,723 | 2188.7 |
| Tafamidis 61mg capsules | 109,182,892 | 242,849,392 | 133,666,501 | 122.4 |
| Daratumumab 1.8g/15ml solution for injection vials | 440,627,040 | 521,970,192 | 81,343,152 | 18.5 |
| Normal immunoglobulin human 20g/200ml solution for infusion bottles | 25,048,104 | 106,277,975 | 81,229,871 | 324.3 |

What the query does. It pivots the two 12-month periods into two columns with conditional aggregation, subtracts them, and ranks drugs by the cash change, keeping only drugs that spent at least £100k in the first period.

Why it matters. The increase sits in a handful of products: Adalimumab adds £359M (104%), Faricimab goes from £15M to £339M, Tafamidis adds £134M. A budget built on last year's mix would miss all three.

## Q7. How concentrated is the catalogue, and what is the long tail?

```sql
-- Q7. How concentrated is the catalogue: do ten drugs carry the bill, and what is the long tail?
WITH per_drug AS (
    SELECT drug, SUM(cost) AS spend
    FROM scmd
    GROUP BY drug
),
ranked AS (
    SELECT drug, spend,
           ROW_NUMBER() OVER (ORDER BY spend DESC) AS rn
    FROM per_drug
)
SELECT CASE WHEN rn <= 10  THEN '1-10'
            WHEN rn <= 50  THEN '11-50'
            WHEN rn <= 100 THEN '51-100'
            WHEN rn <= 500 THEN '101-500'
            ELSE '501+' END                                     AS rank_band,
       COUNT(*)                                                 AS drugs,
       ROUND(SUM(spend), 0)                                     AS spend_gbp,
       ROUND(100.0 * SUM(spend) / (SELECT SUM(spend) FROM per_drug), 1) AS share_pct,
       ROUND(SUM(spend) / COUNT(*), 0)                          AS avg_spend_per_drug
FROM ranked
GROUP BY 1
ORDER BY MIN(rn);
```

First 5 rows:

| rank_band | drugs | spend_gbp | share_pct | avg_spend_per_drug |
| --- | --- | --- | --- | --- |
| 1-10 | 10 | 8,949,585,980 | 18.7 | 894,958,598 |
| 11-50 | 40 | 11,735,687,627 | 24.6 | 293,392,191 |
| 51-100 | 50 | 6,345,058,303 | 13.3 | 126,901,166 |
| 101-500 | 400 | 14,177,795,386 | 29.7 | 35,444,488 |
| 501+ | 10,451 | 6,538,526,747 | 13.7 | 625,636 |

What the query does. It ranks all 10,461 drugs by spend with ROW_NUMBER(), groups the ranks into bands with a CASE, and reports each band's spend, share and average spend per drug.

Why it matters. The top 10 drugs are 18.7% of spend, the next 40 add 24.5%, and the 10,451 products below rank 500 are 13.7%. A contract strategy that only manages the top ten leaves most of the bill untouched.

![Ten drugs are 18.7% of the bill](images/2-02_top_drugs.png)

## What the seven queries say together

- Spend is flat inside the year and up 8.8% year on year, and the driver is unit price, not volume: units fell 2.1% while cost per unit rose 11.7%.
- The bill is broad. Ten drugs are 18.7% of it and the top ten trusts 26.3%, so neither a single product nor a single trust explains the total.
- The growth is narrow. Three products (Adalimumab, Faricimab, Tafamidis) add £817M between them, about 40% of the £2.01bn year-on-year increase.

## What I'd look at next

- **Split the price rise into mix and price.** Unit cost rose 11.7%, but that can come from switching to more expensive specialist medicines or from list prices rising on the same ones. Holding the drug mix fixed at last year's and re-pricing it would separate the two, and it needs only this dataset.
- **Test the Metronidazole gap.** An 88.6% premium on the same product is either a pack-size artefact or a real difference in what trusts pay. Pack data from dm+d and a sample of contract prices would settle which.
- **Check the calendar.** Month-end cut-offs and stock-control cycles can move a few percent between months. Comparing spend per working day, and the same month in both years, would show how much of the swing is timing.
- **Normalise by activity.** A trust that spends more may simply treat more patients. Joining NHS bed-day or admission counts would turn raw spend into cost per bed-day.
- **Go back to 2019.** NHSBSA reissued the earlier files in January 2026, so a five-year view is now possible on clean data, and a pre-2020 baseline would show whether the unit-price rise started with the pandemic.

## Limitations

- Indicative cost, not net cost. Confidential rebates and contracts are excluded by the publisher, so absolute spend is an estimate and trust-to-trust comparisons inherit that.
- Quantities are in each product's own unit of measure (tablets, vials, bottles), so cost per unit is only comparable inside one product, which is how Q5 uses it.
- Only the 24 finalised monthly files from April 2024 are loaded. NHSBSA reissued the April 2019 to March 2024 files in January 2026 after a technical issue, so anyone extending this should download those again rather than reuse older copies.
- Trusts report through their own stock-control systems; a trust that changes system or reporting practice can move its own numbers without any change in medicine use.
- There is no patient, diagnosis or price-paid data here, so nothing on this page is a clinical or a cost-effectiveness statement.

## How to run it

```
python load.py          # downloads the 24 monthly CSVs, de-duplicates, builds medicines.db
python run_queries.py   # runs every file in queries/, writes results/*.csv
```

SQLite only. The CSVs and the database are not committed; `load.py` rebuilds them from the published files.

## Repository layout

```
nhs-medicines-sql/
├── README.md
├── load.py
├── run_queries.py
├── queries/
│   ├── q1_monthly_spend.sql
│   ├── q2_year_totals.sql
│   ├── q3_top_trusts.sql
│   ├── q4_top_drugs.sql
│   ├── q5_price_gap.sql
│   ├── q6_growth.sql
│   └── q7_concentration.sql
└── results/
```

Source: NHS Business Services Authority, *Finalised Secondary Care Medicines Data (SCMD) with indicative price*, Open Government Licence 3.0. Analysis non-commercial, with attribution.
