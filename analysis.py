"""Task 2 - Customer Retention & Churn Analysis (IBM Telco Customer Churn, 7,043 subscribers)."""
import pandas as pd, numpy as np, matplotlib.pyplot as plt, seaborn as sns
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler
sns.set_theme(style="whitegrid"); OUT = "outputs/"
df = pd.read_csv("data/WA_Fn-UseC_-Telco-Customer-Churn.csv")

# ---------------------------------------------------------------- 1. CLEAN
n_raw = len(df); dups = int(df.customerID.duplicated().sum())
blank = df.TotalCharges.str.strip().eq("").sum()
df["TotalCharges"] = pd.to_numeric(df.TotalCharges, errors="coerce").fillna(0)   # 11 brand-new customers (tenure 0)
df["Churned"] = (df.Churn == "Yes").astype(int)
df["SeniorCitizen"] = df.SeniorCitizen.map({0: "No", 1: "Yes"})
df["TenureBand"] = pd.cut(df.tenure, [-1, 12, 24, 48, 72], labels=["0-12 mo", "13-24 mo", "25-48 mo", "49-72 mo"])
addons = ["OnlineSecurity", "OnlineBackup", "DeviceProtection", "TechSupport", "StreamingTV", "StreamingMovies"]
df["AddOns"] = (df[addons] == "Yes").sum(axis=1)

# ---------------------------------------------------------------- 2. KPIs
rate = df.Churned.mean(); ch = df[df.Churned == 1]
mrr = df.MonthlyCharges.sum(); mrr_lost = ch.MonthlyCharges.sum()
hazard = df.Churned.sum() / df.tenure.sum()                   # churn events per customer-month
by = lambda c: df.groupby(c, observed=True).Churned.agg(["mean", "size"]).rename(columns={"mean": "churn", "size": "n"})
contract, internet, pay, tband = by("Contract"), by("InternetService"), by("PaymentMethod"), by("TenureBand")
tech, sec, senior, partner, paperless, addon = by("TechSupport"), by("OnlineSecurity"), by("SeniorCitizen"), by("Partner"), by("PaperlessBilling"), by("AddOns")
m2m_new = df[(df.Contract == "Month-to-month") & (df.tenure <= 12)]; first_year_share = (ch.tenure <= 12).mean()
def val5y(g):                                                  # expected revenue per customer over a 60-month horizon
    h = g.Churned.sum() / g.tenure.sum(); return g.MonthlyCharges.mean() * sum((1 - h) ** t for t in range(60))
ltv = df.groupby("Contract").apply(val5y, include_groups=False)
avg_ten_ch, avg_ten_ret = ch.tenure.mean(), df[df.Churned == 0].tenure.mean()

# Kaplan-Meier style retention curves by contract (tenure = duration, Churned = event)
def km(g):
    s, out = 1.0, []
    for t in range(1, 73):
        risk = (g.tenure >= t).sum(); ev = ((g.tenure == t) & (g.Churned == 1)).sum()
        s *= 1 - ev / risk if risk else 1; out.append(s)
    return pd.Series(out, index=range(1, 73))
curves = {c: km(g) for c, g in df.groupby("Contract")}; all_curve = km(df)

# Driver model: logistic regression (associations, not causal effects)
X = pd.get_dummies(df.drop(columns=["customerID", "Churn", "Churned", "TenureBand", "TotalCharges", "AddOns"]), drop_first=True).astype(float)
num = ["tenure", "MonthlyCharges"]; Xtr, Xte, ytr, yte = train_test_split(X, df.Churned, test_size=.25, random_state=42, stratify=df.Churned)
sc = StandardScaler().fit(Xtr[num]); Xtr, Xte = Xtr.copy(), Xte.copy(); Xtr[num] = sc.transform(Xtr[num]); Xte[num] = sc.transform(Xte[num])
lr = LogisticRegression(max_iter=2000).fit(Xtr, ytr); auc = roc_auc_score(yte, lr.predict_proba(Xte)[:, 1])
coef = pd.Series(lr.coef_[0], index=X.columns).sort_values(); drivers = pd.concat([coef.head(8), coef.tail(8)])

# ---------------------------------------------------------------- 3. CHARTS
def bars(ax, s, title, color="#4f6bed", rot=0):
    s.churn.mul(100).plot.bar(ax=ax, color=color, rot=rot, title=title); ax.axhline(rate * 100, ls="--", color="grey"); ax.set_ylabel("Churn rate (%)"); ax.set_xlabel("")
    for i, (v, n) in enumerate(zip(s.churn, s.n)): ax.text(i, v * 100 + .5, f"{v:.0%}", ha="center", fontsize=9)
fig, ax = plt.subplots(2, 3, figsize=(16, 9))
bars(ax[0, 0], contract, "Churn by Contract"); bars(ax[0, 1], internet, "Churn by Internet Service"); bars(ax[0, 2], pay, "Churn by Payment Method", rot=20)
bars(ax[1, 0], tband, "Churn by Tenure Band"); bars(ax[1, 1], tech, "Churn by Tech Support", color="#2a9d8f"); bars(ax[1, 2], addon, "Churn by # of Add-on Services", color="#2a9d8f")
plt.tight_layout(); plt.savefig(OUT + "churn_by_segment.png", dpi=150); plt.close()
fig, ax = plt.subplots(figsize=(9, 5))
for c, s in curves.items(): ax.plot(s.index, s.values * 100, label=c)
ax.plot(all_curve.index, all_curve.values * 100, "k--", label="All customers"); ax.set_xlabel("Months since sign-up"); ax.set_ylabel("Customers retained (%)")
ax.set_title("Retention Curves by Contract (Kaplan-Meier)"); ax.legend(); plt.tight_layout(); plt.savefig(OUT + "retention_curves.png", dpi=150); plt.close()
pv = df.pivot_table(index="Contract", columns="TenureBand", values="Churned", aggfunc="mean", observed=True)
fig, ax = plt.subplots(1, 2, figsize=(15, 4.5)); sns.heatmap(pv, annot=True, fmt=".0%", cmap="Reds", ax=ax[0]); ax[0].set_title("Churn: Contract x Tenure Cohort"); ax[0].set_ylabel(""); ax[0].set_xlabel("")
pv2 = df.pivot_table(index="InternetService", columns="Contract", values="Churned", aggfunc="mean"); sns.heatmap(pv2, annot=True, fmt=".0%", cmap="Reds", ax=ax[1]); ax[1].set_title("Churn: Internet Service x Contract"); ax[1].set_ylabel(""); ax[1].set_xlabel("")
plt.tight_layout(); plt.savefig(OUT + "cohort_heatmaps.png", dpi=150); plt.close()
fig, ax = plt.subplots(figsize=(9, 6)); drivers.plot.barh(ax=ax, color=["#2a9d8f" if v < 0 else "#e4572e" for v in drivers]); ax.set_title(f"Churn Drivers (logistic regression, test AUC {auc:.2f})\nred = raises churn risk, green = lowers it")
ax.set_xlabel("Coefficient (log-odds)"); plt.tight_layout(); plt.savefig(OUT + "churn_drivers.png", dpi=150); plt.close()
fig, ax = plt.subplots(1, 2, figsize=(13, 4.5)); sns.histplot(data=df, x="tenure", hue="Churn", bins=36, multiple="stack", ax=ax[0]); ax[0].set_title("Customers by Tenure (months)")
sns.boxplot(data=df, x="Churn", y="MonthlyCharges", ax=ax[1]); ax[1].set_title("Monthly Charges: Churned vs Retained"); plt.tight_layout(); plt.savefig(OUT + "tenure_and_charges.png", dpi=150); plt.close()
for name, t in {"churn_by_contract": contract, "churn_by_tenure_band": tband, "churn_by_internet": internet, "churn_by_payment": pay}.items(): t.to_csv(OUT + f"tables/{name}.csv")
pd.DataFrame({"months": all_curve.index, "retained_all": all_curve.values, **{f"retained_{c}": s.values for c, s in curves.items()}}).to_csv(OUT + "tables/retention_curves.csv", index=False)
coef.rename("coef").to_csv(OUT + "tables/driver_coefficients.csv")

# ---------------------------------------------------------------- 4. REPORT
f = lambda s, k: s.churn[k]
top_up = coef.tail(3).index.tolist(); top_dn = coef.head(3).index.tolist()
md = f"""# Customer Retention & Churn - Insights (Telco, 7,043 subscribers)

**Data note:** the dataset is a single snapshot with tenure in months. It has no sign-up dates and no stated churn reasons, so "cohorts" are tenure bands, retention curves use tenure as time-to-event, and "reasons" are statistical risk drivers (associations, not proven causes). Cleaning: {dups} duplicate IDs; {blank} blank TotalCharges (new customers with tenure 0) set to 0.

## KPIs
| Metric | Value |
|---|---|
| Customers | {n_raw:,} |
| Churned | {int(df.Churned.sum()):,} ({rate:.1%}) |
| Monthly recurring revenue (MRR) | ${mrr:,.0f} |
| MRR lost to churners | ${mrr_lost:,.0f} ({mrr_lost/mrr:.1%}) |
| Avg tenure: churned vs retained | {avg_ten_ch:.0f} vs {avg_ten_ret:.0f} months |
| Share of churners lost in first 12 months | {first_year_share:.0%} |
| Retention at 12 / 24 / 48 months | {all_curve[12]:.0%} / {all_curve[24]:.0%} / {all_curve[48]:.0%} |

## Findings
- **Contract is the strongest lever:** month-to-month churn is **{f(contract,'Month-to-month'):.0%}** vs {f(contract,'One year'):.0%} (1-year) and {f(contract,'Two year'):.0%} (2-year). Month-to-month customers are {contract.n['Month-to-month']/n_raw:.0%} of the base.
- **Early-life risk:** customers in their first 12 months churn at **{f(tband,'0-12 mo'):.0%}**, against {f(tband,'49-72 mo'):.0%} after 4 years. New month-to-month customers (<=12 months) churn at {m2m_new.Churned.mean():.0%}.
- **Internet service:** fibre-optic customers churn at **{f(internet,'Fiber optic'):.0%}** vs {f(internet,'DSL'):.0%} for DSL and {f(internet,'No'):.0%} with no internet; fibre is also the more expensive service, so price/value perception is a likely factor.
- **Payment method:** electronic-check payers churn at **{f(pay,'Electronic check'):.0%}**, roughly 2.5-3x the automatic methods ({f(pay,'Credit card (automatic)'):.0%} credit card, {f(pay,'Bank transfer (automatic)'):.0%} bank transfer).
- **Service/support:** customers without tech support churn at {f(tech,'No'):.0%} vs {f(tech,'Yes'):.0%} with it; without online security {f(sec,'No'):.0%} vs {f(sec,'Yes'):.0%}.
- **Demographics:** senior citizens churn at {f(senior,'Yes'):.0%} vs {f(senior,'No'):.0%}; customers with a partner {f(partner,'Yes'):.0%} vs {f(partner,'No'):.0%} without.
- **Expected 5-year revenue per customer** (avg monthly charge x expected months retained, capped at 60): month-to-month ≈ ${ltv['Month-to-month']:,.0f}, one-year ≈ ${ltv['One year']:,.0f}, two-year ≈ ${ltv['Two year']:,.0f}.
- **Model drivers** (logistic regression, test AUC {auc:.2f}): strongest churn-increasing signals - {', '.join(top_up)}; strongest protective signals - {', '.join(top_dn)}.

## Recommendations
1. **Convert month-to-month customers to 1/2-year contracts** with a loyalty discount or free add-on. Longer-contract customers churn at {f(contract,'Two year'):.0%}-{f(contract,'One year'):.0%} vs {f(contract,'Month-to-month'):.0%}; part of that gap is self-selection, so pilot the offer and measure the real uplift.
2. **Build a first-year onboarding programme** (welcome call, week-4 and month-3 check-ins), since {first_year_share:.0%} of all churn happens in the first 12 months.
3. **Push automatic payments:** offer a small discount or bill credit for switching from electronic check to card/bank autopay.
4. **Bundle tech support and online security** free for 3-6 months for new fibre customers, and investigate fibre service quality and pricing.
5. **Target the highest-risk segment first:** new, month-to-month, fibre, electronic-check customers (see heatmaps) with retention offers before they churn; use the model's risk score to prioritise outreach.
6. **Collect churn-reason data** (exit survey, cancellation code) and sign-up dates so true cohort analysis and causal testing become possible.
"""
open(OUT + "insights.md", "w").write(md); print(md)
