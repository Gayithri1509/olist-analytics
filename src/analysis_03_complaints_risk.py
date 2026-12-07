import unicodedata

import numpy as np
import pandas as pd
from scipy.stats import norm
from sqlalchemy import text

from config import PROCESSED_DIR, ROOT, get_engine


def clean(s):
    s = unicodedata.normalize("NFKD", str(s).lower())
    return "".join(c for c in s if not unicodedata.combining(c))


TOPICS = {
    "not_received": ["nao recebi", "nao chegou", "nao foi entregue", "nunca chegou", "ainda nao recebi"],
    "late_delivery": ["atras", "demor", "prazo", "fora do prazo"],
    "damaged_defect": ["quebrad", "danific", "defeito", "estragad", "amassad", "rasgad", "nao funciona"],
    "wrong_item": ["errado", "diferente", "outro produto", "trocad", "nao corresponde", "nao e o produto"],
    "missing_item": ["falt", "incompleto", "so veio", "apenas um", "veio so"],
}

df = pd.read_csv(PROCESSED_DIR / "orders_analysis.csv", parse_dates=["purchase_ts", "delivered_ts"])

print("=== A. Complaint topics in 1-2 star reviews with a comment ===")
sql = """
SELECT order_id, review_score, review_comment_message AS msg
FROM order_reviews_clean
WHERE review_score <= 2 AND TRIM(COALESCE(review_comment_message,'')) <> ''
"""
rv = pd.read_sql(text(sql), get_engine())
rv = rv.merge(df[["order_id", "is_late"]], on="order_id", how="left")
rv["txt"] = rv["msg"].map(clean)
for t, kws in TOPICS.items():
    rv[t] = rv["txt"].map(lambda s: any(k in s for k in kws))
rv["any_topic"] = rv[list(TOPICS)].any(axis=1)
rv["group"] = rv["is_late"].map({1.0: "late", 0.0: "on time"}).fillna("not delivered")
print("comments analysed:", len(rv))
print((100 * rv[list(TOPICS) + ["any_topic"]].mean()).round(1).to_string())
print("\nshare by delivery group (%):")
print(rv.groupby("group")[list(TOPICS) + ["any_topic"]].mean().mul(100).round(1).to_string())
print("\ncomments per group:", rv["group"].value_counts().to_dict())

sample = rv.sample(50, random_state=42)[["order_id", "review_score", "msg"] + list(TOPICS)]
sample["my_manual_label"] = ""
sample.to_csv(ROOT / "reports" / "complaint_sample_for_manual_check.csv", index=False)
print("saved 50-review sample for manual check")

print("\n=== B. Revenue at risk from a late first order (ASSUMPTION based) ===")
net = df[~df["order_status"].isin(["canceled", "unavailable"])].sort_values(
    ["customer_unique_id", "purchase_ts", "order_id"])
first = net.groupby("customer_unique_id").head(1).copy()
n_orders = net.groupby("customer_unique_id").size().rename("n_orders")
first = first.join(n_orders, on="customer_unique_id")
first["came_back"] = (first["n_orders"] > 1).astype(int)
a = first[first["is_late"] == 1]
b = first[first["is_late"] == 0]
pa, pb = a["came_back"].mean(), b["came_back"].mean()
se = np.sqrt(pa * (1 - pa) / len(a) + pb * (1 - pb) / len(b))
diff = pb - pa
p_val = 2 * (1 - norm.cdf(abs(diff) / se))
aov = net["payment_value"].mean()
print(f"late-first customers: {len(a)} | repeat {pa:.4f}")
print(f"on-time-first customers: {len(b)} | repeat {pb:.4f}")
print(f"gap (on-time minus late): {diff:.4f}, 95% CI [{diff-1.96*se:.4f}, {diff+1.96*se:.4f}], p={p_val:.3f}")
print(f"avg order value (net orders): {aov:.2f} BRL")
for label, g in [("low", max(diff - 1.96 * se, 0)), ("mid", diff), ("high", diff + 1.96 * se)]:
    print(f"customers not returning ({label}): {g * len(a):.0f} -> revenue about {g * len(a) * aov:,.0f} BRL")
print("ASSUMPTIONS: gap is caused by lateness, a lost return order equals the average order value, "
      "window is only about 2 years.")