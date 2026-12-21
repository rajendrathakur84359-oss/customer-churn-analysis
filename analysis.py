"""Customer churn analysis: drivers, revenue at risk, and a risk score.

Run: python generate_data.py && python analysis.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

plt.rcParams.update({"figure.figsize": (9, 4.8), "axes.spines.top": False,
                     "axes.spines.right": False, "font.size": 10})
BLUE, TEAL, ORANGE, RED = "#2563eb", "#0d9488", "#f59e0b", "#dc2626"

df = pd.read_csv("data/telecom_customers.csv")
print(f"Raw shape: {df.shape}; missing:\n{df.isna().sum()[df.isna().sum() > 0]}")
df["city_tier"] = df["city_tier"].fillna("Unknown")
for c in ["autopay", "senior_citizen", "churned"]:
    df[c] = df[c].astype(bool)

def churn_table(col):
    return (df.groupby(col, observed=True)
            .agg(customers=("customer_id", "count"), churned=("churned", "sum"),
                 churn_rate_pct=("churned", "mean"),
                 monthly_revenue_inr=("monthly_charge_inr", "sum"))
            .assign(churn_rate_pct=lambda x: (x.churn_rate_pct * 100).round(1))
            .sort_values("churn_rate_pct", ascending=False))

kpis = pd.DataFrame([{
    "customers": len(df),
    "churned_customers": int(df.churned.sum()),
    "churn_rate_pct": round(df.churned.mean() * 100, 1),
    "monthly_revenue_inr": int(df.monthly_charge_inr.sum()),
    "monthly_revenue_lost_to_churn_inr": int(df.loc[df.churned, "monthly_charge_inr"].sum()),
    "avg_tenure_churned_months": round(df.loc[df.churned, "tenure_months"].mean(), 1),
    "avg_tenure_retained_months": round(df.loc[~df.churned, "tenure_months"].mean(), 1),
}])
print("\nKPIs\n", kpis.T)

by_contract = churn_table("contract_type")
by_plan = churn_table("plan")
df["tenure_band"] = pd.cut(df.tenure_months, [0, 6, 12, 24, 48, 100],
                           labels=["0-6m", "7-12m", "13-24m", "25-48m", "48m+"])
by_tenure = churn_table("tenure_band")
df["ticket_band"] = pd.cut(df.support_tickets_6m, [-1, 0, 1, 2, 100],
                           labels=["0", "1", "2", "3+"])
by_tickets = churn_table("ticket_band")
by_autopay = churn_table("autopay")
by_late = churn_table(df.late_payments_6m.clip(upper=3).rename("late_payments_capped"))

# Transparent rule-based risk score for currently-active customers.
active = df[~df.churned].copy()
active["risk_score"] = (
    (active.contract_type == "Monthly") * 30
    + (active.tenure_months <= 12) * 25
    + (active.support_tickets_6m >= 2) * 20
    + (active.late_payments_6m >= 1) * 15
    + (~active.autopay) * 10)
active["risk_segment"] = pd.cut(active.risk_score, [-1, 24, 49, 74, 100],
                                labels=["Low", "Medium", "High", "Critical"])
risk = (active.groupby("risk_segment", observed=True)
        .agg(customers=("customer_id", "count"),
             monthly_revenue_at_risk_inr=("monthly_charge_inr", "sum"))
        .assign(share_of_active_pct=lambda x: (x.customers / len(active) * 100).round(1)))

for name, t in [("By contract", by_contract), ("By tenure", by_tenure),
                ("By support tickets", by_tickets), ("Risk segments", risk)]:
    print(f"\n{name}\n", t)

# Charts
fig, ax = plt.subplots()
by_contract.churn_rate_pct.plot.bar(ax=ax, color=RED)
ax.set(title="Churn rate by contract type (%)", ylabel="Churn (%)", xlabel="")
fig.tight_layout(); fig.savefig("outputs/charts/01_churn_by_contract.png", dpi=180); plt.close(fig)

fig, ax = plt.subplots()
by_tenure.reindex(["0-6m", "7-12m", "13-24m", "25-48m", "48m+"]).churn_rate_pct.plot.bar(ax=ax, color=BLUE)
ax.set(title="New customers churn most: churn rate by tenure (%)", ylabel="Churn (%)", xlabel="Tenure")
fig.tight_layout(); fig.savefig("outputs/charts/02_churn_by_tenure.png", dpi=180); plt.close(fig)

fig, ax = plt.subplots()
by_tickets.reindex(["0", "1", "2", "3+"]).churn_rate_pct.plot.bar(ax=ax, color=ORANGE)
ax.set(title="Support pain predicts churn (%)", ylabel="Churn (%)", xlabel="Support tickets (6 months)")
fig.tight_layout(); fig.savefig("outputs/charts/03_churn_by_tickets.png", dpi=180); plt.close(fig)

fig, ax = plt.subplots()
risk.monthly_revenue_at_risk_inr.div(1e5).plot.bar(ax=ax, color=TEAL)
ax.set(title="Monthly revenue at risk by customer risk segment (₹ lakh)",
       ylabel="₹ lakh / month", xlabel="Risk segment")
fig.tight_layout(); fig.savefig("outputs/charts/04_revenue_at_risk.png", dpi=180); plt.close(fig)

with pd.ExcelWriter("outputs/churn_summary.xlsx", engine="openpyxl") as xl:
    kpis.to_excel(xl, sheet_name="KPIs", index=False)
    by_contract.to_excel(xl, sheet_name="By Contract")
    by_tenure.to_excel(xl, sheet_name="By Tenure")
    by_plan.to_excel(xl, sheet_name="By Plan")
    by_tickets.to_excel(xl, sheet_name="By Support Tickets")
    by_autopay.to_excel(xl, sheet_name="By Autopay")
    risk.to_excel(xl, sheet_name="Risk Segments")
kpis.to_csv("outputs/kpi_summary.csv", index=False)
print("\nSaved charts + outputs/churn_summary.xlsx")
