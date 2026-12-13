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
