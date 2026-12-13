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
