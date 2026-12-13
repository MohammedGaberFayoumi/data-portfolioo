-- Q5. For the same drug, which trusts pay above the national rate per unit?
WITH national AS (
    SELECT drug, SUM(cost) / NULLIF(SUM(qty), 0) AS national_cpu, SUM(cost) AS spend
    FROM scmd
    GROUP BY drug
    HAVING SUM(cost) >= 5000000
),
per_trust AS (
    SELECT s.drug, s.trust,
           SUM(s.cost) / NULLIF(SUM(s.qty), 0) AS cpu,
           SUM(s.cost)                          AS spend
    FROM scmd s
    JOIN national n ON n.drug = s.drug
    GROUP BY s.drug, s.trust
    HAVING SUM(s.cost) >= 100000
)
SELECT p.drug,
       p.trust,
       ROUND(p.cpu, 2)                                  AS cost_per_unit,
       ROUND(n.national_cpu, 2)                         AS national_cost_per_unit,
       ROUND(100.0 * p.cpu / n.national_cpu - 100, 1)   AS pct_vs_national,
       ROUND(p.spend, 0)                                AS spend_gbp
FROM per_trust p
JOIN national n ON n.drug = p.drug
ORDER BY pct_vs_national DESC
LIMIT 10;
