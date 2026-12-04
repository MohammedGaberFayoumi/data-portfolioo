WITH q AS (
  SELECT *, NTILE(5) OVER (ORDER BY euribor3m) AS euribor_quintile
  FROM calls
)
SELECT euribor_quintile,
       ROUND(MIN(euribor3m), 2)          AS euribor3m_min,
       ROUND(MAX(euribor3m), 2)          AS euribor3m_max,
       COUNT(*)                          AS calls,
       ROUND(100.0 * AVG(converted), 1)  AS conversion_pct
FROM q
GROUP BY euribor_quintile
ORDER BY euribor_quintile;
