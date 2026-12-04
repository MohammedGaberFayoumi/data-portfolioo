SELECT month,
       COUNT(*)                          AS calls,
       ROUND(100.0 * AVG(converted), 1)  AS conversion_pct,
       RANK() OVER (ORDER BY AVG(converted) DESC) AS rank_by_conversion
FROM calls
GROUP BY month
ORDER BY rank_by_conversion;
