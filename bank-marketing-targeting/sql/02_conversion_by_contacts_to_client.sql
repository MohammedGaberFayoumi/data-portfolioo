WITH banded AS (
  SELECT CASE WHEN campaign >= 6 THEN '6+' ELSE CAST(campaign AS TEXT) END AS contacts_to_client,
         converted
  FROM calls
)
SELECT contacts_to_client,
       COUNT(*)                          AS calls,
       SUM(converted)                    AS subscribed,
       ROUND(100.0 * AVG(converted), 1)  AS conversion_pct,
       ROUND(100.0 * SUM(converted) / (SELECT SUM(converted) FROM calls), 1) AS share_of_all_subscribers
FROM banded
GROUP BY contacts_to_client
ORDER BY contacts_to_client;
