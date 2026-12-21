"""Generate a realistic simulated telecom customer dataset for churn analysis.

Synthetic data for portfolio/learning purposes; fixed seed = reproducible.
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
N = 8000

tenure = np.clip(rng.gamma(shape=2.0, scale=11, size=N).astype(int), 1, 72)
contract = rng.choice(["Monthly", "Annual", "2-Year"], size=N, p=[0.55, 0.32, 0.13])
plan = rng.choice(["Basic", "Standard", "Premium"], size=N, p=[0.38, 0.42, 0.20])
base_charge = {"Basic": 399, "Standard": 699, "Premium": 1199}
monthly_charge = np.array([base_charge[p] for p in plan]) * rng.normal(1, 0.12, N)
support_tickets = rng.poisson(1.1, N)
late_payments = rng.poisson(0.7, N)
autopay = rng.random(N) < 0.58
data_usage_gb = np.clip(rng.normal(45, 22, N), 2, 150)
city_tier = rng.choice(["Tier 1", "Tier 2", "Tier 3"], size=N, p=[0.45, 0.35, 0.20])
senior = rng.random(N) < 0.14

# Churn probability: short tenure, monthly contract, support pain and
# late payments push customers away; autopay and long contracts retain.
logit = (-1.55
         - 0.035 * tenure
         + np.where(contract == "Monthly", 0.95, np.where(contract == "Annual", -0.25, -0.75))
         + 0.38 * support_tickets
         + 0.45 * late_payments
         - np.where(autopay, 0.55, 0)
         + np.where(plan == "Premium", 0.15, 0)
         + 0.004 * (monthly_charge - 700)
         - 0.008 * data_usage_gb)
p_churn = 1 / (1 + np.exp(-logit))
churned = rng.random(N) < p_churn

df = pd.DataFrame({
    "customer_id": [f"CUST{20000+i}" for i in range(N)],
    "tenure_months": tenure,
    "contract_type": contract,
    "plan": plan,
    "monthly_charge_inr": monthly_charge.round(0),
    "data_usage_gb": data_usage_gb.round(1),
    "support_tickets_6m": support_tickets,
    "late_payments_6m": late_payments,
    "autopay": autopay,
    "city_tier": city_tier,
    "senior_citizen": senior,
    "churned": churned,
})
df.loc[rng.choice(df.index, 45, replace=False), "city_tier"] = np.nan
df.to_csv("data/telecom_customers.csv", index=False)
print(f"Wrote {len(df):,} customers; churn rate {df.churned.mean()*100:.1f}%")
