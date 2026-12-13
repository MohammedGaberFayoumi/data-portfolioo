-- Q2. Year on year: what did the two twelve-month periods cost, and what drove the change?
SELECT CASE WHEN ym < '202504' THEN '2024-04 to 2025-03'
            ELSE '2025-04 to 2026-03' END                  AS period,
       COUNT(DISTINCT ym)                                  AS months,
       COUNT(DISTINCT trust)                               AS trusts,
       COUNT(DISTINCT drug)                                AS drugs,
       ROUND(SUM(cost), 0)                                 AS spend_gbp,
       ROUND(SUM(qty), 0)                                  AS units,
       ROUND(SUM(cost) / NULLIF(SUM(qty), 0), 2)           AS cost_per_unit
FROM scmd
GROUP BY 1
ORDER BY 1;
