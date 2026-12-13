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
