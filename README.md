# Customer Churn & Retention Dashboard — Power BI

**Sign-ups grew 18%, but net adds fell 28%. Who is leaving, when, and why?**

An end-to-end Power BI project for **NimbusNet Broadband Pvt Ltd**, a fictional Indian fibre-broadband provider with about 24,000 home subscribers in 13 cities. It covers two fiscal years (FY2024-25 and FY2025-26, April to March), with amounts in ₹. The report tracks subscribers month by month, finds the drivers of churn, measures cohort retention and customer lifetime value, and produces a scored list of customers to call before they leave.

![Executive Summary](images/01_executive_summary.jpg)

---

## 1. Business problem

In FY26 NimbusNet ran a "No lock-in" campaign to win more sign-ups. Sign-ups did rise, but the subscriber base grew much more slowly than planned. Leadership wanted to know:

1. How fast are we losing customers, and how much revenue does that cost?
2. Which contracts, regions and customer groups churn the most, and why?
3. How long do new customers stay, and what is a customer worth?
4. Which current customers are most likely to leave next?

## 2. Key results (FY26 vs FY25)

| KPI | FY25 | FY26 | Change |
|---|---|---|---|
| New sign-ups | 10,007 | 11,843 | **+18.3%** |
| Customers lost | 4,697 | 8,004 | **+70.4%** |
| Net adds | +5,310 | +3,839 | **−27.7%** |
| Average monthly churn | 2.13% | 2.86% | +0.73 pts |
| Annualised churn | 22.7% | 29.4% | +6.7 pts |
| Revenue lost to churn (annualised) | ₹4.28 Cr | ₹7.33 Cr | +71% |
| Customer lifetime value (CLV) | ₹20,399 | ₹15,233 | **−25.3%** |
| Active subscribers (31 March) | 20,310 | 24,149 | +18.9% |

*Monthly churn = customers who cancelled in the month ÷ customers active at the start of the month. CLV = ARPU × 60% gross margin ÷ monthly churn.*

## 3. Insights

- **No-lock-in plans drive most of the churn.** Month-to-month customers churn **5.87% a month**, against **0.89%** on annual plans (6.6×). The "No lock-in" campaign raised their share of new sign-ups from **40% to 62%**, so the base now leans towards the riskiest contract. They were 69% of all customers lost in FY26.
- **A new rival is taking South India.** A low-price fibre competitor launched in Bengaluru, Hyderabad and Chennai in July 2025. South month-to-month churn jumped to **9.47%**, against **4.40%** in the other regions. In those three cities about **57–59%** of leavers name a "competitor offer", and that reason is now **30% of all churn** (11% in FY25).
- **The first 3 months are the riskiest.** Customers churn at **8.06%** a month in their first 3 months, four times the **1.90%** of customers past their first year. Installation and router tickets dominate this period. **2,613 customers** left within 3 months of joining in FY26.
- **Support problems predict churn.** Customers with **3+ tickets in the last 3 months** churn at **8.43%**, **3.8×** the rate of customers with no tickets (2.20%). Manual (non-autopay) payers churn at 3.44% against 2.51% for autopay.
- **Newer cohorts keep fewer customers.** FY25 sign-up cohorts kept about **78–80%** of customers after 6 months. FY26 cohorts kept only **67–70%**.
- **2,434 customers are at risk right now** (10% of the base). They pay **₹19.1 L a month**, or **₹2.29 Cr a year**. In a back-test, customers who scored 60+ in December 2025 churned at **23.2%** over the next 3 months, against **5.7%** for everyone else (4.1×).

## 4. Recommendations

| # | Action | Estimated impact (revenue kept per year) |
|---|---|---|
| 1 | Move month-to-month customers to a 12-month plan at the existing 15% annual discount, offered at month 2 and at every price change | **+₹80 L** net of the discount, if 30% of month-to-month customers switch |
| 2 | South response: price-lock and a free speed upgrade for month-to-month customers in Bengaluru, Hyderabad and Chennai | **+₹65 L** if South month-to-month churn falls halfway back to the rest-of-India level (9.5% → 6.9%) |
| 3 | First-90-days care: installation quality checks, a day-7 and day-30 call, and a router swap within 48 hours | **+₹90 L** if early-tenure churn falls from 8.1% to 5.0% |
| 4 | Call the at-risk list every month (top scores first) with a retention offer, and fix open tickets first | **+₹57 L** if 1 in 4 at-risk customers is saved |

The actions overlap (for example, some at-risk customers are month-to-month customers in the South), so the realistic combined impact is about **₹2 Cr a year**, against ₹7.33 Cr of revenue lost to churn in FY26.

## 5. Dashboard pages

| Page | What it answers |
|---|---|
| **Executive Summary** | Active subscribers, net adds, monthly churn and its change, revenue lost to churn, CLV; monthly customers lost and churn % against last year; sign-ups against customers lost by quarter; churn by contract and by region; key insights |
| **Churn Drivers** | Churn by region and contract, customers lost by churn reason, churn by tenure band, churn by number of support tickets, and a city scorecard |
| **Retention & At-Risk** | ARPU, expected lifetime, CLV, at-risk customers and revenue at risk; a cohort retention grid (M1 to M18); CLV by contract; the at-risk customer list with a scoring guide |

![Churn Drivers](images/02_churn_drivers.jpg)
![Retention & At-Risk](images/03_retention_at_risk.jpg)

## 6. Data model

The model is a **star schema**: 2 fact tables and 3 dimension tables.

```
          dim_date ─────────────┐
         /        \             ┆ (inactive: ChurnDate)
fact_subscription  fact_tickets ┆
     |      \        /          ┆
 dim_plan    dim_customer ──────┘
```

| Table | Rows | Description |
|---|---|---|
| `fact_subscription` | 500,877 | One row per customer per month active: plan, MRR billed, tenure in months, support tickets in the last 3 months, days paid late, churn flag |
| `fact_tickets` | 112,901 | Support tickets: date, category (installation, router, slow speed, outage, billing), resolution hours |
| `dim_customer` | 36,850 | Sign-up date, city, state, region, contract, payment method, acquisition channel, status, churn date and reason |
| `dim_plan` | 4 | Basic 100 Mbps (₹499) to Gigabit 1 Gbps (₹1,499) |
| `dim_date` | 730 | DAX calendar with fiscal year, fiscal quarter and fiscal month (April–March) |

- Subscriber counts are **semi-additive**: active subscribers and closing MRR take the last month in the filter context, not a sum.
- The relationship from `dim_customer[ChurnDate]` to the calendar is **inactive** and switched on with `USERELATIONSHIP`. It gives an independent count of customers lost by cancel date, which matches the fact-table count exactly.
- The cohort grid ignores the Fiscal Year slicer (edited visual interaction), so each sign-up quarter always shows its full history. Months a cohort has not reached yet are left blank, not shown as 0%.
- The data source path is a **Power Query parameter** (`DataFolder`). Auto date/time is off and implicit measures are discouraged.

## 7. DAX highlights

There are 59 measures in display folders: Subscribers, Churn, Revenue, Cohorts, At-Risk, Support and Cards.

```DAX
Churn Rate % = DIVIDE ( [Churned Customers], [Subscriber Months] )

Active Subscribers =
VAR m = MAX ( fact_subscription[MonthStart] )
RETURN CALCULATE ( COUNTROWS ( fact_subscription ), dim_date[Date] = m, fact_subscription[Churned] = 0 )

CLV = DIVIDE ( [ARPU] * [Gross Margin % (assumed)], [Churn Rate %] )

Cohort Retention % =
VAR n        = SELECTEDVALUE ( fact_subscription[Retention Month No] )
VAR lastM    = CALCULATE ( MAX ( fact_subscription[MonthStart] ), REMOVEFILTERS () )
VAR lastSign = MAX ( dim_customer[SignupDate] )
VAR still    = CALCULATE ( DISTINCTCOUNT ( fact_subscription[CustomerID] ), REMOVEFILTERS ( dim_date ) )
RETURN
    IF ( ISBLANK ( n ) || SELECTEDVALUE ( dim_customer[Cohort] ) = "Before FY25"
            || EOMONTH ( lastSign, n - 1 ) + 1 > lastM,      -- cohort has not reached month n yet
        BLANK (),
        DIVIDE ( still, [Cohort Size] ) )

Risk Score =                                  -- 0 to 100, for customers active in the latest month
VAR m = [Latest Month]
VAR r = CALCULATETABLE ( fact_subscription, dim_date[Date] = m, fact_subscription[Churned] = 0 )
RETURN IF ( NOT ISEMPTY ( r ),
    VAR ten  = MAXX ( r, fact_subscription[TenureMonths] )
    VAR t3   = MAXX ( r, fact_subscription[Tickets3M] )
    VAR late = MAXX ( r, fact_subscription[DaysLate] )
    VAR con  = SELECTEDVALUE ( dim_customer[Contract] )
    RETURN IF ( con = "Month-to-Month", 30, IF ( con = "Quarterly", 10, 0 ) )
         + IF ( ten <= 5, 20, 0 ) + IF ( t3 >= 3, 20, IF ( t3 >= 1, 10, 0 ) )
         + IF ( SELECTEDVALUE ( dim_customer[PaymentMethod] ) = "Manual (UPI/Cash)", 10, 0 )
         + IF ( late > 0, 10, 0 )
         + IF ( SELECTEDVALUE ( dim_customer[Region] ) = "South" && con = "Month-to-Month", 10, 0 ) )

At-Risk Customers =
VAR lm = [Latest Month]
RETURN COUNTROWS ( FILTER (
    CALCULATETABLE ( VALUES ( dim_customer[CustomerID] ),
        TREATAS ( CALCULATETABLE ( VALUES ( fact_subscription[CustomerID] ),
                      dim_date[Date] = lm, fact_subscription[Churned] = 0 ),
                  dim_customer[CustomerID] ) ),
    [Risk Score] >= 60 ) )
```

The full list is in [`DAX_Measures.md`](DAX_Measures.md). The key figures were checked in DAX query view against an independent pandas calculation and match exactly: FY26 subscriber-months 2,80,088, customers lost 8,004, subscription revenue ₹20,32,03,180.15, revenue lost to churn ₹7,32,80,143.20, CLV ₹15,232.62, and 2,434 at-risk customers paying ₹19,11,890.85 a month.

## 8. Tools and techniques

Power BI Desktop · Power Query (M) · DAX · star-schema modelling · subscription metrics (churn rate, net adds, ARPU, MRR, CLV) · cohort retention analysis · rule-based churn risk scoring with a back-test · semi-additive measures · inactive relationships with USERELATIONSHIP · TREATAS · time intelligence (SAMEPERIODLASTYEAR) · conditional formatting · edited visual interactions · synced slicers · **PBIP / TMDL / PBIR project format** (the model and every visual are text files, so changes can be reviewed in Git) · Python (pandas, NumPy) to generate the dataset

## 9. Repository structure

```
├── Customer_Churn_Retention_Dashboard.pbix            # open in Power BI Desktop
├── Customer_Churn_Retention_Dashboard.pbip            # project file (text-based, Git-friendly)
├── Customer_Churn_Retention_Dashboard.SemanticModel/  # TMDL: tables, measures, relationships
├── Customer_Churn_Retention_Dashboard.Report/         # report pages and visuals (PBIR JSON)
├── data/                                              # 4 CSV source tables
├── scripts/generate_data.py                           # reproducible data generator
├── DAX_Measures.md
└── images/                                            # dashboard screenshots
```

## 10. How to run

1. Clone the repo and open `Customer_Churn_Retention_Dashboard.pbix` in Power BI Desktop.
2. Go to **Transform data → Manage parameters → DataFolder** and set it to your local `data\` folder path (it must end with `\`).
3. Click **Refresh**.

To regenerate the data: `python scripts/generate_data.py` (needs pandas and NumPy).

> The data is synthetic. It was generated with `scripts/generate_data.py` (seed 42), with contract-level churn rates, an early-tenure risk window, ticket- and payment-driven churn, festive sign-up peaks and a competitor launch in three South Indian cities built in. NimbusNet is a fictional company. The ₹ impact estimates rest on stated assumptions (30% plan switch, a 60% gross margin, a 1-in-4 save rate) and are meant as sizing, not forecasts.

---

**Author:** Rahman · Data Analyst · [LinkedIn](https://linkedin.com/in/rahman17309) · [Portfolio](https://rahman17309.github.io)
