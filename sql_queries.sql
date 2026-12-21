-- Customer churn analysis in SQL (table: customers, from data/telecom_customers.csv)

-- 1. Overall churn and revenue lost
SELECT COUNT(*) AS customers,
       SUM(CASE WHEN churned THEN 1 ELSE 0 END) AS churned,
       ROUND(AVG(CASE WHEN churned THEN 1.0 ELSE 0 END) * 100, 1) AS churn_rate_pct,
       SUM(CASE WHEN churned THEN monthly_charge_inr END) AS monthly_revenue_lost
FROM customers;

-- 2. Churn by contract type
SELECT contract_type, COUNT(*) AS customers,
       ROUND(AVG(CASE WHEN churned THEN 1.0 ELSE 0 END) * 100, 1) AS churn_rate_pct
FROM customers GROUP BY contract_type ORDER BY churn_rate_pct DESC;

-- 3. Churn by tenure band
SELECT CASE WHEN tenure_months <= 6 THEN '0-6m'
            WHEN tenure_months <= 12 THEN '7-12m'
            WHEN tenure_months <= 24 THEN '13-24m'
            WHEN tenure_months <= 48 THEN '25-48m' ELSE '48m+' END AS tenure_band,
       COUNT(*) AS customers,
       ROUND(AVG(CASE WHEN churned THEN 1.0 ELSE 0 END) * 100, 1) AS churn_rate_pct
FROM customers GROUP BY tenure_band;

-- 4. Do support tickets and late payments predict churn?
SELECT support_tickets_6m, COUNT(*) AS customers,
       ROUND(AVG(CASE WHEN churned THEN 1.0 ELSE 0 END) * 100, 1) AS churn_rate_pct
FROM customers GROUP BY support_tickets_6m ORDER BY support_tickets_6m;

-- 5. High-risk active customers to target for retention
SELECT customer_id, tenure_months, contract_type, monthly_charge_inr,
       support_tickets_6m, late_payments_6m
FROM customers
WHERE NOT churned AND contract_type = 'Monthly' AND tenure_months <= 12
  AND (support_tickets_6m >= 2 OR late_payments_6m >= 1)
ORDER BY monthly_charge_inr DESC;
