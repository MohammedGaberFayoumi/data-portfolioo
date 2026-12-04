SELECT contact,
       poutcome,
       COUNT(*)                          AS calls,
       SUM(converted)                    AS subscribed,
       ROUND(100.0 * AVG(converted), 1)  AS conversion_pct
FROM calls
GROUP BY contact, poutcome
ORDER BY contact, conversion_pct DESC;
