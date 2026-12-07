# DAX Measures — Customer Churn & Retention Dashboard

59 measures in the `_Measures` table, grouped by display folder.


## Subscribers

| Measure | DAX |
|---|---|
| Subscriber Months | `COUNTROWS ( fact_subscription )` |
| Opening Subscribers | `VAR m = MIN ( fact_subscription[MonthStart] ) RETURN CALCULATE ( COUNTROWS ( fact_subscription ), dim_date[Date] = m, fact_subscription[TenureMonths] > 0 )` |
| Active Subscribers | `VAR m = MAX ( fact_subscription[MonthStart] ) RETURN CALCULATE ( COUNTROWS ( fact_subscription ), dim_date[Date] = m, fact_subscription[Churned] = 0 )` |
| Active Subscribers PY | `CALCULATE ( [Active Subscribers], SAMEPERIODLASTYEAR ( dim_date[Date] ) )` |
| New Subscribers | `CALCULATE ( COUNTROWS ( fact_subscription ), fact_subscription[TenureMonths] = 0 )` |
| Churned Customers | `CALCULATE ( COUNTROWS ( fact_subscription ), fact_subscription[Churned] = 1 )` |
| Net Adds | `[New Subscribers] - [Churned Customers]` |
| Net Adds PY | `CALCULATE ( [Net Adds], SAMEPERIODLASTYEAR ( dim_date[Date] ) )` |
| New Subscribers PY | `CALCULATE ( [New Subscribers], SAMEPERIODLASTYEAR ( dim_date[Date] ) )` |
| Customers Lost (by cancel date) | `CALCULATE ( COUNTROWS ( dim_customer ), USERELATIONSHIP ( dim_customer[ChurnDate], dim_date[Date] ) )` |

## Churn

| Measure | DAX |
|---|---|
| Churn Rate % | `DIVIDE ( [Churned Customers], [Subscriber Months] )` |
| Churn Rate % PY | `CALCULATE ( [Churn Rate %], SAMEPERIODLASTYEAR ( dim_date[Date] ) )` |
| Churn Change (pts) | `IF ( NOT ISBLANK ( [Churn Rate % PY] ), ( [Churn Rate %] - [Churn Rate % PY] ) * 100 )` |
| Annualised Churn % | `IF ( NOT ISBLANK ( [Churn Rate %] ), 1 - ( 1 - [Churn Rate %] ) ^ 12 )` |
| Month-to-Month Churn % | `CALCULATE ( [Churn Rate %], dim_customer[Contract] = "Month-to-Month" )` |
| Annual Contract Churn % | `CALCULATE ( [Churn Rate %], dim_customer[Contract] = "Annual" )` |
| South M2M Churn % | `CALCULATE ( [Churn Rate %], dim_customer[Contract] = "Month-to-Month", dim_customer[Region] = "South" )` |
| Early-Tenure Churn % | `CALCULATE ( [Churn Rate %], fact_subscription[TenureMonths] <= 2 )` |
| Established Churn % | `CALCULATE ( [Churn Rate %], fact_subscription[TenureMonths] >= 12 )` |
| High-Ticket Churn % | `CALCULATE ( [Churn Rate %], fact_subscription[Tickets3M] >= 3 )` |
| No-Ticket Churn % | `CALCULATE ( [Churn Rate %], fact_subscription[Tickets3M] = 0 )` |
| High-Ticket Churn Multiple | `DIVIDE ( [High-Ticket Churn %], [No-Ticket Churn %] )` |
| Manual Pay Churn % | `CALCULATE ( [Churn Rate %], dim_customer[PaymentMethod] = "Manual (UPI/Cash)" )` |
| Competitor Churn | `CALCULATE ( [Churned Customers], dim_customer[ChurnReason] = "Competitor offer" )` |
| Competitor Churn Share % | `DIVIDE ( [Competitor Churn], [Churned Customers] )` |
| Churned Customers PY | `CALCULATE ( [Churned Customers], SAMEPERIODLASTYEAR ( dim_date[Date] ) )` |

## Revenue

| Measure | DAX |
|---|---|
| Subscription Revenue | `SUM ( fact_subscription[MRR] )` |
| Subscription Revenue PY | `CALCULATE ( [Subscription Revenue], SAMEPERIODLASTYEAR ( dim_date[Date] ) )` |
| Revenue YoY % | `DIVIDE ( [Subscription Revenue] - [Subscription Revenue PY], [Subscription Revenue PY] )` |
| Closing MRR | `VAR m = MAX ( fact_subscription[MonthStart] ) RETURN CALCULATE ( SUM ( fact_subscription[MRR] ), dim_date[Date] = m, fact_subscription[Churned] = 0 )` |
| ARPU | `DIVIDE ( [Subscription Revenue], [Subscriber Months] )` |
| MRR Lost to Churn | `CALCULATE ( SUM ( fact_subscription[MRR] ), fact_subscription[Churned] = 1 )` |
| Annual Revenue Lost to Churn | `[MRR Lost to Churn] * 12` |
| Annual Revenue Lost PY | `CALCULATE ( [Annual Revenue Lost to Churn], SAMEPERIODLASTYEAR ( dim_date[Date] ) )` |
| Gross Margin % (assumed) | `0.6` |
| Customer Lifetime (months) | `DIVIDE ( 1, [Churn Rate %] )` |
| CLV | `DIVIDE ( [ARPU] * [Gross Margin % (assumed)], [Churn Rate %] )` |
| CLV PY | `CALCULATE ( [CLV], SAMEPERIODLASTYEAR ( dim_date[Date] ) )` |

## Cohorts

| Measure | DAX |
|---|---|
| Cohort Size | `COUNTROWS ( dim_customer )` |
| Cohort Retention % | `VAR n = SELECTEDVALUE ( fact_subscription[Retention Month No] ) VAR lastM = CALCULATE ( MAX ( fact_subscription[MonthStart] ), REMOVEFILTERS () ) VAR lastSignup = MAX ( dim_customer[SignupDate] ) VAR still = CALCULATE ( DISTINCTCOUNT ( fact_subscription[CustomerID] ), REMOVEFILTERS ( dim_date ) ) RETURN IF ( ISBLANK ( n ) \|\| SELECTEDVALUE ( dim_customer[Cohort] ) = "Before FY25" \|\| EOMONTH ( lastSignup, n - 1 ) + 1 > lastM, BLANK (), DIVIDE ( still, [Cohort Size] ) )` |

## At-Risk

| Measure | DAX |
|---|---|
| Latest Month | `CALCULATE ( MAX ( fact_subscription[MonthStart] ), REMOVEFILTERS ( dim_customer ), REMOVEFILTERS ( dim_plan ) )` |
| Risk Score | `VAR m = [Latest Month] VAR r = CALCULATETABLE ( fact_subscription, dim_date[Date] = m, fact_subscription[Churned] = 0 ) RETURN IF ( NOT ISEMPTY ( r ), VAR ten = MAXX ( r, fact_subscription[TenureMonths] ) VAR t3 = MAXX ( r, fact_subscription[Tickets3M] ) VAR late = MAXX ( r, fact_subscription[DaysLate] ) VAR con = SELECTEDVALUE ( dim_customer[Contract] ) VAR pay = SELECTEDVALUE ( dim_customer[PaymentMethod] ) VAR reg = SELECTEDVALUE ( dim_customer[Region] ) RETURN IF ( con = "Month-to-Month", 30, IF ( con = "Quarterly", 10, 0 ) ) + IF ( ten <= 5, 20, 0 ) + IF ( t3 >= 3, 20, IF ( t3 >= 1, 10, 0 ) ) + IF ( pay = "Manual (UPI/Cash)", 10, 0 ) + IF ( late > 0, 10, 0 ) + IF ( reg = "South" && con = "Month-to-Month", 10, 0 ) )` |
| Current MRR | `VAR lm = [Latest Month] RETURN CALCULATE ( SUM ( fact_subscription[MRR] ), dim_date[Date] = lm, fact_subscription[Churned] = 0 )` |
| At-Risk Customers | `VAR lm = [Latest Month] RETURN COUNTROWS ( FILTER ( CALCULATETABLE ( VALUES ( dim_customer[CustomerID] ), TREATAS ( CALCULATETABLE ( VALUES ( fact_subscription[CustomerID] ), dim_date[Date] = lm, fact_subscription[Churned] = 0 ), dim_customer[CustomerID] ) ), [Risk Score] >= 60 ) )` |
| MRR at Risk | `VAR lm = [Latest Month] RETURN SUMX ( FILTER ( CALCULATETABLE ( VALUES ( dim_customer[CustomerID] ), TREATAS ( CALCULATETABLE ( VALUES ( fact_subscription[CustomerID] ), dim_date[Date] = lm, fact_subscription[Churned] = 0 ), dim_customer[CustomerID] ) ), [Risk Score] >= 60 ), [Current MRR] )` |
| Annual Revenue at Risk | `[MRR at Risk] * 12` |
| At-Risk Share % | `VAR lm = [Latest Month] RETURN DIVIDE ( [At-Risk Customers], COUNTROWS ( CALCULATETABLE ( VALUES ( dim_customer[CustomerID] ), TREATAS ( CALCULATETABLE ( VALUES ( fact_subscription[CustomerID] ), dim_date[Date] = lm, fact_subscription[Churned] = 0 ), dim_customer[CustomerID] ) ) ) )` |
| AR Score | `VAR s = [Risk Score] RETURN IF ( s >= 60, s )` |
| AR Monthly Bill | `IF ( [Risk Score] >= 60, [Current MRR] )` |
| AR Tenure (months) | `VAR lm = [Latest Month] RETURN IF ( [Risk Score] >= 60, CALCULATE ( MAX ( fact_subscription[TenureMonths] ), dim_date[Date] = lm ) )` |
| AR Tickets (3 months) | `VAR lm = [Latest Month] RETURN IF ( [Risk Score] >= 60, CALCULATE ( MAX ( fact_subscription[Tickets3M] ), dim_date[Date] = lm ) + 0 )` |

## Support

| Measure | DAX |
|---|---|
| Tickets | `COUNTROWS ( fact_tickets )` |
| Tickets per 100 Subscribers | `DIVIDE ( [Tickets], [Subscriber Months] ) * 100` |
| Avg Resolution Hours | `AVERAGE ( fact_tickets[ResolutionHours] )` |

## Cards

| Measure | DAX |
|---|---|
| Subscription Revenue Cr | `DIVIDE ( [Subscription Revenue], 1e7 )` |
| Annual Revenue Lost Cr | `DIVIDE ( [Annual Revenue Lost to Churn], 1e7 )` |
| Annual Revenue Lost L | `DIVIDE ( [Annual Revenue Lost to Churn], 1e5 )` |
| Annual Revenue at Risk L | `DIVIDE ( [Annual Revenue at Risk], 1e5 )` |
| Closing MRR L | `DIVIDE ( [Closing MRR], 1e5 )` |

## Calculated columns

| Table | Column | DAX |
|---|---|---|
| dim_customer | Cohort | `IF ( SignupDate < 1-Apr-2024, "Before FY25", "FY" & fiscal year & " Q" & fiscal quarter )  — sorted by Cohort Order` |
| fact_subscription | Tenure Band | `SWITCH ( TRUE (), TenureMonths <= 2, "0-3 months", <= 5, "4-6 months", <= 11, "7-12 months", <= 23, "1-2 years", "2+ years" )` |
| fact_subscription | Ticket Band | `No tickets / 1-2 tickets / 3+ tickets (support tickets in the last 3 months)` |
| fact_subscription | Retention Month | `SWITCH ( TenureMonths, 1, "M1", 3, "M3", 6, "M6", 12, "M12", 18, "M18", BLANK () )` |

`ContractOrder` (sort column for Contract) is added in Power Query, not DAX: a calculated sort column that reads the column it sorts creates a circular dependency.
