import pandas as pd
from sqlalchemy import text

from config import PROCESSED_DIR, get_engine

SQL = """
SELECT e.*,
       pc.category_english AS primary_category,
       ti.seller_id AS primary_seller,
       s.seller_state AS seller_state
FROM v_orders_enriched e
LEFT JOIN (
  SELECT order_id, product_id, seller_id
  FROM (
    SELECT i.order_id, i.product_id, i.seller_id,
           ROW_NUMBER() OVER (
             PARTITION BY i.order_id
             ORDER BY CAST(i.price AS DECIMAL(12,2)) DESC, i.order_item_id
           ) AS rn
    FROM order_items i
  ) t
  WHERE rn = 1
) ti ON ti.order_id = e.order_id
LEFT JOIN products_clean pc ON pc.product_id = ti.product_id
LEFT JOIN sellers s ON s.seller_id = ti.seller_id
"""

df = pd.read_sql(text(SQL), get_engine())
for col in ["items_value", "freight_value", "payment_value"]:
    df[col] = pd.to_numeric(df[col])

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
out = PROCESSED_DIR / "orders_analysis.csv"
df.to_csv(out, index=False)

print("rows:", len(df))
print("distinct orders:", df["order_id"].nunique())
print("no primary category:", df["primary_category"].isna().sum())
print("saved:", out)