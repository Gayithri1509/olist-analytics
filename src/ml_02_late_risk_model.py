import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import KFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from config import PROCESSED_DIR, ROOT

df = pd.read_csv(PROCESSED_DIR / "orders_analysis.csv", parse_dates=["purchase_ts", "estimated_ts"])
d = df[df["is_late"].notna() & df["primary_seller"].notna()].copy()
d["is_late"] = d["is_late"].astype(int)
d["promised_days"] = (d["estimated_ts"].dt.normalize() - d["purchase_ts"].dt.normalize()).dt.days
d["cross_state"] = (d["seller_state"] != d["customer_state"]).astype(int)
d["month"] = d["purchase_ts"].dt.month
d["dow"] = d["purchase_ts"].dt.dayofweek
for c in ["items_value", "freight_value", "items_count"]:
    d[c] = d[c].fillna(0)
d = d.sort_values("purchase_ts").reset_index(drop=True)

cut = d["purchase_ts"].quantile(0.8)
train = d[d["purchase_ts"] <= cut].copy().reset_index(drop=True)
test = d[d["purchase_ts"] > cut].copy().reset_index(drop=True)
print(f"split date: {cut.date()} | train {len(train)} (late {train['is_late'].mean():.3%}) | test {len(test)} (late {test['is_late'].mean():.3%})")

# seller history from the TRAIN period only; out-of-fold inside train to avoid label leakage
prior, K = train["is_late"].mean(), 20
train["seller_late_rate"] = np.nan
for tr_i, va_i in KFold(5, shuffle=True, random_state=42).split(train):
    s = train.iloc[tr_i].groupby("primary_seller")["is_late"].agg(["sum", "count"])
    rate = (s["sum"] + K * prior) / (s["count"] + K)
    train.loc[va_i, "seller_late_rate"] = train.loc[va_i, "primary_seller"].map(rate).fillna(prior).values
s = train.groupby("primary_seller")["is_late"].agg(["sum", "count"])
full_rate = (s["sum"] + K * prior) / (s["count"] + K)
test["seller_late_rate"] = test["primary_seller"].map(full_rate).fillna(prior)

NUM = ["promised_days", "items_value", "freight_value", "items_count", "cross_state",
       "month", "dow", "seller_late_rate"]
CAT = ["customer_state", "seller_state", "primary_category"]
y_tr, y_te = train["is_late"].values, test["is_late"].values


def report(name, p):
    row = {"model": name, "pr_auc": round(average_precision_score(y_te, p), 4),
           "roc_auc": round(roc_auc_score(y_te, p), 4)}
    for share in (0.05, 0.10, 0.20):
        flag = p >= np.quantile(p, 1 - share)
        row[f"top{int(share * 100)}%_precision"] = round(y_te[flag].mean(), 3)
        row[f"top{int(share * 100)}%_recall"] = round(y_te[flag].sum() / y_te.sum(), 3)
    return row


rows = [{"model": "no skill (late rate in test)", "pr_auc": round(y_te.mean(), 4), "roc_auc": 0.5}]
rows.append(report("seller history only", test["seller_late_rate"].values))

pre = ColumnTransformer([("num", StandardScaler(), NUM),
                         ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=20), CAT)])
logit = Pipeline([("pre", pre), ("clf", LogisticRegression(max_iter=2000, class_weight="balanced"))])
logit.fit(train[NUM + CAT], y_tr)
rows.append(report("logistic regression", logit.predict_proba(test[NUM + CAT])[:, 1]))

lt, le = train[NUM + CAT].copy(), test[NUM + CAT].copy()
for c in CAT:
    cats = d[c].astype("category").cat.categories
    lt[c] = pd.Categorical(lt[c], categories=cats)
    le[c] = pd.Categorical(le[c], categories=cats)
lgbm = LGBMClassifier(n_estimators=300, learning_rate=0.05, num_leaves=31, min_child_samples=50,
                      subsample=0.8, subsample_freq=1, colsample_bytree=0.8, random_state=42, verbose=-1)
lgbm.fit(lt, y_tr)
rows.append(report("LightGBM", lgbm.predict_proba(le)[:, 1]))

res = pd.DataFrame(rows)
print(res.to_string(index=False))
res.to_csv(ROOT / "reports" / "late_risk_model_metrics.csv", index=False)

imp = pd.Series(lgbm.booster_.feature_importance("gain"), index=NUM + CAT).sort_values(ascending=False)
print("\nLightGBM feature importance (gain):")
print((100 * imp / imp.sum()).round(1).to_string())