import numpy as np
import pandas as pd

from config import PROCESSED_DIR, ROOT

df = pd.read_csv(PROCESSED_DIR / "orders_analysis.csv", parse_dates=["purchase_ts", "delivered_ts"])
d = df[df["delivered_ts"].notna() & df["review_score"].notna() & df["is_late"].notna()].copy()
d["is_late"] = d["is_late"].astype(int)
d["low"] = (d["review_score"] <= 2).astype(int)
print("analysed orders:", len(d), "| late:", int(d["is_late"].sum()))


def gap(a, b):
    diff = a.mean() - b.mean()
    se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    return diff, diff - 1.96 * se, diff + 1.96 * se


def stratified(data, keys, col, min_n):
    rows = []
    for _, g in data.groupby(keys):
        a = g.loc[g["is_late"] == 1, col]
        b = g.loc[g["is_late"] == 0, col]
        if len(a) >= min_n and len(b) >= min_n:
            rows.append((len(a), a.mean() - b.mean(),
                         a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)))
    r = pd.DataFrame(rows, columns=["n_late", "gap", "var"])
    w = r["n_late"] / r["n_late"].sum()
    g = (w * r["gap"]).sum()
    se = np.sqrt((w ** 2 * r["var"]).sum())
    covered = r["n_late"].sum() / (data["is_late"] == 1).sum()
    return g, g - 1.96 * se, g + 1.96 * se, len(r), covered


results = []
late = d[d["is_late"] == 1]
ontime = d[d["is_late"] == 0]
for col in ["review_score", "low"]:
    g, lo, hi = gap(late[col], ontime[col])
    results.append(dict(control="none (raw gap)", metric=col, gap=g, ci_low=lo,
                        ci_high=hi, cells=1, late_orders_covered=1.0))

CONTROLS = {
    "category + customer state": (["primary_category", "customer_state"], 10),
    "customer state + seller state": (["customer_state", "seller_state"], 10),
    "category + customer state + seller state": (["primary_category", "customer_state", "seller_state"], 5),
}
for name, (keys, min_n) in CONTROLS.items():
    for col in ["review_score", "low"]:
        g, lo, hi, cells, cov = stratified(d, keys, col, min_n)
        results.append(dict(control=name, metric=col, gap=g, ci_low=lo,
                            ci_high=hi, cells=cells, late_orders_covered=cov))

out = pd.DataFrame(results).round(3)
print(out.to_string(index=False))
out.to_csv(ROOT / "reports" / "controlled_comparison.csv", index=False)
print("saved reports/controlled_comparison.csv")