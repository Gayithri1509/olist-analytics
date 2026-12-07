import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from config import PROCESSED_DIR, ROOT

FIG = ROOT / "reports" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
df = pd.read_csv(PROCESSED_DIR / "orders_analysis.csv", parse_dates=["purchase_ts", "delivered_ts"])
dv = df[df["delivered_ts"].notna()].copy()


def wilson(k, n, z=1.96):
    p = k / n
    denom = 1 + z ** 2 / n
    centre = (p + z ** 2 / (2 * n)) / denom
    half = z * np.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / denom
    return centre - half, centre + half


print("\n=== 1. Seller stage vs courier stage (days) ===")
cols = ["approval_to_carrier_days", "carrier_to_customer_days", "delivery_days"]
print(dv.groupby("is_late")[cols].agg(["mean", "median"]).round(2).to_string())
print("negative stage values:", (dv[cols[:2]] < 0).sum().to_dict())

print("\n=== 2. Late % by customer state (300+ delivered orders) ===")
st = dv.groupby("customer_state").agg(orders=("order_id", "count"), late=("is_late", "sum"),
                                      avg_days=("delivery_days", "mean"),
                                      avg_review=("review_score", "mean")).reset_index()
st["late_pct"] = 100 * st["late"] / st["orders"]
ci = [wilson(r.late, r.orders) for r in st.itertuples()]
st["ci_low"] = [100 * c[0] for c in ci]
st["ci_high"] = [100 * c[1] for c in ci]
st = st[st["orders"] >= 300].sort_values("late_pct", ascending=False).round(2)
print(st.head(10).to_string(index=False))
st.to_csv(ROOT / "reports" / "state_performance.csv", index=False)

print("\n=== 3. Cross-state vs same-state (order level, primary seller) ===")
x = dv[dv["seller_state"].notna()].copy()
x["cross"] = x["seller_state"] != x["customer_state"]
print(x.groupby("cross").agg(orders=("order_id", "count"),
                             late_pct=("is_late", lambda s: 100 * s.mean()),
                             days=("delivery_days", "mean"),
                             review=("review_score", "mean")).round(2).to_string())
rows = []
for s, g in x.groupby("customer_state"):
    a = g[g["cross"]]
    b = g[~g["cross"]]
    if len(a) >= 50 and len(b) >= 50:
        rows.append((s, len(a), 100 * a["is_late"].mean() - 100 * b["is_late"].mean()))
r = pd.DataFrame(rows, columns=["state", "n_cross", "gap_pp"])
print("within-state late gap, cross minus same (percentage points, weighted):",
      round((r["gap_pp"] * r["n_cross"]).sum() / r["n_cross"].sum(), 2), "| states used:", len(r))

print("\n=== 4. Category performance (500+ delivered orders) ===")
rv = dv[dv["review_score"].notna()]
cat = rv.groupby("primary_category").agg(orders=("order_id", "count"),
                                         avg_review=("review_score", "mean"),
                                         low_pct=("review_score", lambda s: 100 * (s <= 2).mean()),
                                         late_pct=("is_late", lambda s: 100 * s.mean()),
                                         freight=("freight_value", "sum"),
                                         items=("items_value", "sum")).reset_index()
cat["freight_pct_of_price"] = 100 * cat["freight"] / cat["items"]
cat = cat[cat["orders"] >= 500].sort_values("avg_review").round(2)
print(cat.head(10).to_string(index=False))
cat.to_csv(ROOT / "reports" / "category_performance.csv", index=False)

print("\n=== 5. Charts ===")
m = rv.assign(month=rv["purchase_ts"].dt.to_period("M")).groupby("month").agg(
    orders=("order_id", "count"), late_pct=("is_late", lambda s: 100 * s.mean()),
    avg_review=("review_score", "mean"))
m = m[m["orders"] >= 100]
fig, ax1 = plt.subplots(figsize=(10, 4.5))
ax1.plot(m.index.astype(str), m["late_pct"], color="tab:red", marker="o")
ax1.set_ylabel("Late %", color="tab:red")
ax1.tick_params(axis="x", rotation=60)
ax2 = ax1.twinx()
ax2.plot(m.index.astype(str), m["avg_review"], color="tab:blue", marker="s")
ax2.set_ylabel("Avg review", color="tab:blue")
plt.title("Late delivery % and average review by month")
plt.tight_layout()
plt.savefig(FIG / "monthly_late_vs_review.png", dpi=150)
plt.close()

b = rv.copy()
b["bucket"] = pd.cut(b["delay_days"], [-9999, 0, 3, 7, 14, 9999],
                     labels=["on time", "1-3 late", "4-7 late", "8-14 late", "15+ late"])
bb = b.groupby("bucket", observed=True)["review_score"].mean()
plt.figure(figsize=(7, 4.5))
plt.bar(bb.index.astype(str), bb.values, color="tab:orange")
plt.ylabel("Avg review")
plt.title("Review score by delivery delay")
plt.tight_layout()
plt.savefig(FIG / "review_by_delay.png", dpi=150)
plt.close()
print("saved figures to reports/figures")