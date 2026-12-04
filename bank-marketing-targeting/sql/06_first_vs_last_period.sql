WITH split AS (
  SELECT *, CASE WHEN call_order < 0.8 * (SELECT COUNT(*) FROM calls)
                 THEN 'first 80% of calls' ELSE 'last 20% of calls' END AS period
  FROM calls
)
SELECT period,
       COUNT(*)                                          AS calls,
       ROUND(100.0 * AVG(converted), 1)                  AS conversion_pct,
       ROUND(100.0 * AVG(contact = 'cellular'), 1)       AS cellular_share_pct,
       ROUND(100.0 * AVG(previously_contacted), 1)       AS previously_contacted_pct,
       ROUND(AVG(euribor3m), 2)                          AS avg_euribor3m
FROM split
GROUP BY period;
