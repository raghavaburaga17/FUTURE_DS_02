# FUTURE_DS_02 - Customer Retention & Churn Analysis

Future Interns - Data Science & Analytics Track, Task 2.

## Objective
Identify churn patterns, key retention drivers and customer lifetime trends for a subscription business, with recommendations to reduce customer loss.

## Dataset
IBM Telco Customer Churn sample dataset (7,043 subscribers, 21 attributes): `data/WA_Fn-UseC_-Telco-Customer-Churn.csv`.

## Approach
1. **Clean & validate** the raw data (every step is logged in the report below).
2. **Compute KPIs** and segment the data.
3. **Visualise** the findings (charts in `outputs/`; summary tables in `outputs/tables/` are ready to load into Power BI or Tableau).
4. **Turn findings into recommendations.**

## Repository structure
```
FUTURE_DS_02/
├── data/            # raw dataset (unmodified)
├── src/analysis.py  # full pipeline: cleaning -> KPIs -> charts -> insights.md
├── push_all.sh      # publishes this folder as a public GitHub repo
├── outputs/         # charts, insights.md, tables/*.csv
└── requirements.txt
```

## How to run
```bash
pip install -r requirements.txt
python src/analysis.py
```
Running it regenerates every chart, table and `outputs/insights.md`.

## Results
**Data note:** the dataset is a single snapshot with tenure in months. It has no sign-up dates and no stated churn reasons, so "cohorts" are tenure bands, retention curves use tenure as time-to-event, and "reasons" are statistical risk drivers (associations, not proven causes). Cleaning: 0 duplicate IDs; 11 blank TotalCharges (new customers with tenure 0) set to 0.

### KPIs
| Metric | Value |
|---|---|
| Customers | 7,043 |
| Churned | 1,869 (26.5%) |
| Monthly recurring revenue (MRR) | $456,117 |
| MRR lost to churners | $139,131 (30.5%) |
| Avg tenure: churned vs retained | 18 vs 38 months |
| Share of churners lost in first 12 months | 55% |
| Retention at 12 / 24 / 48 months | 84% / 79% / 71% |

### Findings
- **Contract is the strongest lever:** month-to-month churn is **43%** vs 11% (1-year) and 3% (2-year). Month-to-month customers are 55% of the base.
- **Early-life risk:** customers in their first 12 months churn at **47%**, against 10% after 4 years. New month-to-month customers (<=12 months) churn at 51%.
- **Internet service:** fibre-optic customers churn at **42%** vs 19% for DSL and 7% with no internet; fibre is also the more expensive service, so price/value perception is a likely factor.
- **Payment method:** electronic-check payers churn at **45%**, roughly 2.5-3x the automatic methods (15% credit card, 17% bank transfer).
- **Service/support:** customers without tech support churn at 42% vs 15% with it; without online security 42% vs 15%.
- **Demographics:** senior citizens churn at 42% vs 24%; customers with a partner 20% vs 33% without.
- **Expected 5-year revenue per customer** (avg monthly charge x expected months retained, capped at 60): month-to-month ≈ $2,138, one-year ≈ $3,610, two-year ≈ $3,593.
- **Model drivers** (logistic regression, test AUC 0.84): strongest churn-increasing signals - PaperlessBilling_Yes, StreamingMovies_Yes, InternetService_Fiber optic; strongest protective signals - Contract_Two year, tenure, Contract_One year.

### Recommendations
1. **Convert month-to-month customers to 1/2-year contracts** with a loyalty discount or free add-on. Longer-contract customers churn at 3%-11% vs 43%; part of that gap is self-selection, so pilot the offer and measure the real uplift.
2. **Build a first-year onboarding programme** (welcome call, week-4 and month-3 check-ins), since 55% of all churn happens in the first 12 months.
3. **Push automatic payments:** offer a small discount or bill credit for switching from electronic check to card/bank autopay.
4. **Bundle tech support and online security** free for 3-6 months for new fibre customers, and investigate fibre service quality and pricing.
5. **Target the highest-risk segment first:** new, month-to-month, fibre, electronic-check customers (see heatmaps) with retention offers before they churn; use the model's risk score to prioritise outreach.
6. **Collect churn-reason data** (exit survey, cancellation code) and sign-up dates so true cohort analysis and causal testing become possible.

## Charts
**Churn by segment**

![Churn by segment](outputs/churn_by_segment.png)

**Retention curves**

![Retention curves](outputs/retention_curves.png)

**Tenure-cohort heatmaps**

![Tenure-cohort heatmaps](outputs/cohort_heatmaps.png)

**Churn drivers**

![Churn drivers](outputs/churn_drivers.png)

**Tenure and charges**

![Tenure and charges](outputs/tenure_and_charges.png)

## Tools
Python 3 - pandas, NumPy, Matplotlib, Seaborn, scikit-learn.
