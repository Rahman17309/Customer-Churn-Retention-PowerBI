"""
Synthetic data generator - Customer Churn & Retention Dashboard
NimbusNet Broadband Pvt Ltd (fictional Indian fibre-broadband provider)

Period: FY2024-25 and FY2025-26 (1 Apr 2024 - 31 Mar 2026), amounts in Rs.
Grain of fact_subscription: one row per customer per month in which the
customer was active on the 1st of the month. Churned = 1 in the month the
customer cancelled.

Built-in story (what the dashboard should uncover):
  * Monthly churn rises in FY26. Most of the rise comes from month-to-month
    (no lock-in) plans, whose share of new sign-ups jumped after a
    "No lock-in" campaign in FY26.
  * From July 2025 a low-price fibre competitor launches in Bengaluru,
    Hyderabad and Chennai - South month-to-month churn more than doubles.
  * The first 3 months are the riskiest (installation and router problems).
  * Customers with 3+ support tickets in the last 3 months churn ~3x more.
  * Manual (non-autopay) payers and late payers churn more.

Run: python generate_data.py   (needs pandas, numpy; seed 42)
"""
import os
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- dims
cities = [  # CityID, City, State, Region, weight
    (1, "Delhi", "Delhi", "North", 11), (2, "Gurugram", "Haryana", "North", 6),
    (3, "Jaipur", "Rajasthan", "North", 5), (4, "Lucknow", "Uttar Pradesh", "North", 5),
    (5, "Mumbai", "Maharashtra", "West", 11), (6, "Pune", "Maharashtra", "West", 8),
    (7, "Ahmedabad", "Gujarat", "West", 6), (8, "Bengaluru", "Karnataka", "South", 11),
    (9, "Hyderabad", "Telangana", "South", 9), (10, "Chennai", "Tamil Nadu", "South", 8),
    (11, "Kochi", "Kerala", "South", 4), (12, "Kolkata", "West Bengal", "East", 9),
    (13, "Bhubaneswar", "Odisha", "East", 4),
]
city_df = pd.DataFrame(cities, columns=["CityID", "City", "State", "Region", "w"])
COMPETITOR_CITIES = {8, 9, 10}  # Bengaluru, Hyderabad, Chennai

plans = pd.DataFrame([
    (1, "Basic 100 Mbps", 100, 499, 0.30),
    (2, "Standard 200 Mbps", 200, 699, 0.38),
    (3, "Premium 500 Mbps", 500, 999, 0.22),
    (4, "Gigabit 1 Gbps", 1000, 1499, 0.10),
], columns=["PlanID", "PlanName", "SpeedMbps", "ListPrice", "w"])
CONTRACT_DISC = {"Month-to-Month": 0.0, "Quarterly": 0.05, "Annual": 0.15}
CONTRACT_HAZ = {"Month-to-Month": 0.0215, "Quarterly": 0.0105, "Annual": 0.0048}

months = pd.date_range("2024-04-01", "2026-03-01", freq="MS")
FY26_START = pd.Timestamp("2025-04-01")
COMP_START = pd.Timestamp("2025-07-01")


def new_customers(n, start, end, contract_p):
    span = (end - start).days
    signup = start + pd.to_timedelta(rng.integers(0, span, n), unit="D")
    return pd.DataFrame({
        "SignupDate": signup,
        "CityID": rng.choice(city_df.CityID, n, p=city_df.w / city_df.w.sum()),
        "PlanID": rng.choice(plans.PlanID, n, p=plans.w / plans.w.sum()),
        "Contract": rng.choice(list(CONTRACT_HAZ), n, p=contract_p),
        "PaymentMethod": rng.choice(["UPI Autopay", "Card Autopay", "Manual (UPI/Cash)"], n, p=[0.42, 0.18, 0.40]),
        "AcquisitionChannel": rng.choice(["Online", "Field Sales", "Referral", "Retail Partner"], n, p=[0.38, 0.30, 0.17, 0.15]),
    })


# opening base: signed up Apr 2021 - Mar 2024
base = new_customers(15000, pd.Timestamp("2021-04-01"), pd.Timestamp("2024-03-31"), [0.34, 0.24, 0.42])
# new sign-ups by month: FY25 ~800/month, FY26 ~950/month with a "No lock-in" push
adds = []
for m in months:
    fy26 = m >= FY26_START
    n = int(rng.normal(950 if fy26 else 800, 60) * (1.25 if m.month in (10, 11) else 1.0))  # festive
    p = [0.62, 0.17, 0.21] if fy26 else [0.40, 0.25, 0.35]
    adds.append(new_customers(n, m, m + pd.offsets.MonthEnd(0) + pd.Timedelta(days=1), p))
cust = pd.concat([base] + adds, ignore_index=True)
cust = cust.sort_values("SignupDate").reset_index(drop=True)
cust["CustomerID"] = ["NB" + str(i).zfill(6) for i in range(100001, 100001 + len(cust))]
# a "network trouble" propensity per customer drives tickets
cust["trouble"] = rng.gamma(1.2, 1.0, len(cust))

# ------------------------------------------------------------ simulate
rows, tix = [], []
churn_date = {}
churn_reason = {}
list_price = plans.set_index("PlanID").ListPrice.to_dict()
cid = cust.CustomerID.values
signup = cust.SignupDate.values.astype("datetime64[D]")
city = cust.CityID.values
plan = cust.PlanID.values
contract = cust.Contract.values
pay = cust.PaymentMethod.values
trouble = cust.trouble.values

alive = np.ones(len(cust), bool)
hist = {}  # last 3 months ticket counts per customer
tid = 1
ticket_cats = ["Slow speed", "Outage", "Router / Wi-Fi", "Billing", "Installation"]
for m in months:
    m64 = np.datetime64(m.date())
    me = np.datetime64((m + pd.offsets.MonthEnd(0)).date())
    idx = np.where(alive & (signup <= me))[0]
    ten = ((m.year - pd.DatetimeIndex(signup[idx]).year) * 12 + (m.month - pd.DatetimeIndex(signup[idx]).month)).values
    # tickets this month
    lam = 0.16 * trouble[idx] * np.where(ten <= 2, 2.6, 1.0) * np.where(np.isin(city[idx], list(COMPETITOR_CITIES)) & (m >= COMP_START), 1.15, 1.0)
    t_now = rng.poisson(lam)
    t3 = np.array([t_now[k] + sum(hist.get(cid[i], [])[-2:]) for k, i in enumerate(idx)])
    for k, i in enumerate(idx):
        h = hist.setdefault(cid[i], [])
        h.append(t_now[k])
        if len(h) > 3:
            h.pop(0)
    # late payment
    late_p = np.where(pay[idx] == "Manual (UPI/Cash)", 0.22, 0.03)
    days_late = np.where(rng.random(len(idx)) < late_p, rng.integers(3, 25, len(idx)), 0)
    # churn hazard
    haz = np.array([CONTRACT_HAZ[c] for c in contract[idx]])
    haz *= np.where(ten <= 2, 2.3, np.where(ten <= 5, 1.4, 1.0))
    haz *= np.where(t3 >= 3, 3.0, np.where(t3 >= 1, 1.35, 1.0))
    haz *= np.where(pay[idx] == "Manual (UPI/Cash)", 1.35, 1.0)
    haz *= np.where(days_late > 0, 1.5, 1.0)
    comp = np.isin(city[idx], list(COMPETITOR_CITIES)) & (m >= COMP_START)
    haz *= np.where(comp & (contract[idx] == "Month-to-Month"), 2.7, np.where(comp, 1.35, 1.0))
    haz *= 1.0 if m < FY26_START else 1.06  # general price pressure
    churned = rng.random(len(idx)) < haz
    churned &= ten >= 0
    mrr = np.array([round(list_price[p] * (1 - CONTRACT_DISC[c]), 2) for p, c in zip(plan[idx], contract[idx])])
    for k, i in enumerate(idx):
        rows.append((m.date(), cid[i], int(plan[i]), mrr[k], int(ten[k]), int(t3[k]), int(days_late[k]), int(churned[k])))
        if t_now[k]:
            for _ in range(t_now[k]):
                cat = rng.choice(ticket_cats, p=([0.15, 0.10, 0.25, 0.05, 0.45] if ten[k] <= 2 else [0.34, 0.24, 0.24, 0.14, 0.04]))
                d = m + pd.Timedelta(days=int(rng.integers(0, m.days_in_month)))
                res = float(np.round(rng.gamma(2.0, 9.0 if cat in ("Outage", "Installation") else 5.0), 1))
                tix.append(("T" + str(tid).zfill(7), cid[i], d.date(), cat, res))
                tid += 1
        if churned[k]:
            alive[i] = False
            churn_date[cid[i]] = (m + pd.Timedelta(days=int(rng.integers(0, m.days_in_month)))).date()
            # reason
            if comp[k] and rng.random() < 0.62:
                r = "Competitor offer"
            elif t3[k] >= 3 and rng.random() < 0.7:
                r = "Poor service / outages"
            elif ten[k] <= 2 and rng.random() < 0.55:
                r = "Installation / onboarding issues"
            else:
                r = rng.choice(["Price too high", "Relocation", "Competitor offer", "Poor service / outages", "Other"],
                               p=[0.32, 0.28, 0.14, 0.14, 0.12])
            churn_reason[cid[i]] = r

fact = pd.DataFrame(rows, columns=["MonthStart", "CustomerID", "PlanID", "MRR", "TenureMonths", "Tickets3M", "DaysLate", "Churned"])
tickets = pd.DataFrame(tix, columns=["TicketID", "CustomerID", "TicketDate", "Category", "ResolutionHours"])

city_df = city_df.drop(columns="w")
cust = cust.merge(city_df, on="CityID")
cust["ChurnDate"] = cust.CustomerID.map(churn_date)
cust["ChurnReason"] = cust.CustomerID.map(churn_reason).fillna("")
cust["Status"] = np.where(cust.ChurnDate.notna(), "Churned", "Active")
cust["SignupDate"] = cust.SignupDate.dt.date
dim_customer = cust[["CustomerID", "SignupDate", "City", "State", "Region", "Contract", "PaymentMethod",
                     "AcquisitionChannel", "Status", "ChurnDate", "ChurnReason"]].sort_values("CustomerID")
dim_plan = plans.drop(columns="w")

dim_customer.to_csv(os.path.join(OUT, "dim_customer.csv"), index=False)
dim_plan.to_csv(os.path.join(OUT, "dim_plan.csv"), index=False)
fact.to_csv(os.path.join(OUT, "fact_subscription.csv"), index=False)
tickets.to_csv(os.path.join(OUT, "fact_tickets.csv"), index=False)
print("customers", len(dim_customer), "sub-months", len(fact), "tickets", len(tickets))
