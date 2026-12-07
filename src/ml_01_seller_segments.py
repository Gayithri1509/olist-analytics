import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

from config import PROCESSED_DIR, ROOT

sp = pd.read_csv(PROCESSED_DIR / "powerbi" / "seller_performance.csv")
sp = sp[sp["orders"] >= 20].dropna(subset=["avg_review", "late_pct", "avg_dispatch_days"]).copy()
print("sellers used (20+ orders):", len(sp))

feat = pd.DataFrame({
    "log_orders": np.log1p(sp["orders"]),
    "log_revenue": np.log1p(sp["items_revenue"]),
    "avg_review": sp["avg_review"],
    "late_pct": sp["late_pct"],
    "dispatch_days": sp["avg_dispatch_days"].clip(upper=sp["avg_dispatch_days"].quantile(0.99)),
})
X = StandardScaler().fit_transform(feat)

scores = {}
for k in range(3, 7):
    km = KMeans(n_clusters=k, n_init=10, random_state=42).fit(X)
    scores[k] = silhouette_score(X, km.labels_)
    print(f"k={k}  inertia={km.inertia_:.0f}  silhouette={scores[k]:.3f}")
best_k = max(scores, key=scores.get)
print("chosen k (best silhouette):", best_k)

sp["cluster"] = KMeans(n_clusters=best_k, n_init=10, random_state=42).fit_predict(X)
prof = sp.groupby("cluster").agg(
    sellers=("seller_id", "count"), orders=("orders", "sum"),
    revenue=("items_revenue", "sum"), avg_review=("avg_review", "mean"),
    late_pct=("late_pct", "mean"), dispatch_days=("avg_dispatch_days", "mean")).round(2)
prof["revenue_share_pct"] = (100 * prof["revenue"] / prof["revenue"].sum()).round(1)
print(prof.to_string())

sp.to_csv(ROOT / "reports" / "seller_segments.csv", index=False)
fig_dir = ROOT / "reports" / "figures"
fig_dir.mkdir(parents=True, exist_ok=True)
plt.figure(figsize=(7, 5))
plt.scatter(sp["late_pct"], sp["avg_review"], c=sp["cluster"], cmap="tab10", s=18, alpha=0.8)
plt.xlabel("Late %")
plt.ylabel("Avg review")
plt.title("Seller segments")
plt.tight_layout()
plt.savefig(fig_dir / "seller_segments.png", dpi=150)
print("saved reports/seller_segments.csv and figure")