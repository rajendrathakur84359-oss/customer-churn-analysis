# Customer Churn Analysis (Telecom)

Why do customers leave, how much revenue walks out with them, and which
active customers should the retention team call first? Analysis of
**8,000 telecom customers** with Python, SQL and Excel.

> **About the data:** simulated dataset (`generate_data.py`, fixed seed)
> so the project is fully reproducible. The workflow — cleaning, driver
> analysis, revenue-at-risk and risk scoring — mirrors real churn work.

## Tools & skills
- **Python** (pandas, Matplotlib): cleaning, churn-driver breakdowns,
  rule-based risk scoring, visualisation
- **SQL**: conditional aggregation, tenure banding, retention target list
- **Excel**: multi-sheet churn summary workbook

## Key findings
- Overall churn is **21.3%** (1,701 of 8,000 customers), representing
  **₹16.2 lakh/month** in lost recurring revenue.
- **Contract type is the biggest lever:** monthly-contract customers churn
  at **28.2%**, vs 13.6% (annual) and 11.0% (2-year). Moving customers to
  annual plans is the highest-impact retention move.
- **The first year is the danger zone:** churn is 29.2% in months 0–6 and
  falls to 8.6% after 48 months. Onboarding and early-life care matter most.
- **Support pain predicts churn:** customers with 3+ support tickets in
  6 months churn at **30.8%**, vs 16.8% with zero tickets.
- **Risk scoring:** of active customers, 489 are "Critical" risk and 1,723
  "High" risk, together putting ~₹12.9 lakh/month of revenue at risk —
  a ready-made call list for the retention team.

## Recommendations
1. Incentivise annual contracts for monthly customers in their first year.
2. Proactive check-ins after a customer's 2nd support ticket.
3. Push autopay enrolment (autopay customers churn less).
4. Prioritise Critical/High risk segments for retention offers.

## How to run
```bash
pip install pandas numpy matplotlib openpyxl
python generate_data.py
python analysis.py
```

## Visuals

![Churn by contract](outputs/charts/01_churn_by_contract.png)

![Churn by tenure](outputs/charts/02_churn_by_tenure.png)

![Churn by support tickets](outputs/charts/03_churn_by_tickets.png)

![Revenue at risk](outputs/charts/04_revenue_at_risk.png)

