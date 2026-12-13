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
