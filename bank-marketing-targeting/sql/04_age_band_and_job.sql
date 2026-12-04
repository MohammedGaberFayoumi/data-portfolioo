SELECT job,
       COUNT(*)                          AS calls,
       ROUND(100.0 * AVG(converted), 1)  AS conversion_pct,
       ROUND(AVG(age), 1)                AS avg_age
FROM calls
WHERE job <> 'unknown'
GROUP BY job
HAVING COUNT(*) >= 500
ORDER BY conversion_pct DESC;
