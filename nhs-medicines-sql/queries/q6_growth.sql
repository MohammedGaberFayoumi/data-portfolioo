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
