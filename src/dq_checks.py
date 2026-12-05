from datetime import datetime

import pandas as pd
from sqlalchemy import text

from config import ROOT, get_engine

engine = get_engine()
out = ["# Data Quality Log", "", f"Run: {datetime.now():%Y-%m-%d %H:%M}"]

CHECKS = {
    "Duplicate keys (rows minus distinct)": """
        SELECT 'orders.order_id' AS chk, COUNT(*)-COUNT(DISTINCT order_id) AS dup FROM orders
        UNION ALL SELECT 'customers.customer_id', COUNT(*)-COUNT(DISTINCT customer_id) FROM customers
        UNION ALL SELECT 'products.product_id', COUNT(*)-COUNT(DISTINCT product_id) FROM products
        UNION ALL SELECT 'sellers.seller_id', COUNT(*)-COUNT(DISTINCT seller_id) FROM sellers
        UNION ALL SELECT 'order_reviews.review_id', COUNT(*)-COUNT(DISTINCT review_id) FROM order_reviews
        UNION ALL SELECT 'order_reviews.order_id', COUNT(*)-COUNT(DISTINCT order_id) FROM order_reviews
    """,
    "Orphan checks (should be 0 unless noted)": """
        SELECT 'items without order' AS chk, COUNT(*) AS n FROM order_items i
          LEFT JOIN orders o ON o.order_id=i.order_id WHERE o.order_id IS NULL
        UNION ALL SELECT 'items without product', COUNT(*) FROM order_items i
          LEFT JOIN products p ON p.product_id=i.product_id WHERE p.product_id IS NULL
        UNION ALL SELECT 'items without seller', COUNT(*) FROM order_items i
          LEFT JOIN sellers s ON s.seller_id=i.seller_id WHERE s.seller_id IS NULL
        UNION ALL SELECT 'orders without customer', COUNT(*) FROM orders o
          LEFT JOIN customers c ON c.customer_id=o.customer_id WHERE c.customer_id IS NULL
        UNION ALL SELECT 'orders without payment (expected 1)', COUNT(*) FROM orders o
          LEFT JOIN order_payments p ON p.order_id=o.order_id WHERE p.order_id IS NULL
        UNION ALL SELECT 'orders without items', COUNT(*) FROM orders o
          LEFT JOIN order_items i ON i.order_id=o.order_id WHERE i.order_id IS NULL
        UNION ALL SELECT 'reviews without order', COUNT(*) FROM order_reviews r
          LEFT JOIN orders o ON o.order_id=r.order_id WHERE o.order_id IS NULL
    """,
    "Missing dates in orders (NULL means a business state, keep it)": """
        SELECT
          SUM(order_approved_at IS NULL OR CAST(order_approved_at AS CHAR)='') AS no_approved,
          SUM(order_delivered_carrier_date IS NULL OR CAST(order_delivered_carrier_date AS CHAR)='') AS no_carrier,
          SUM(order_delivered_customer_date IS NULL OR CAST(order_delivered_customer_date AS CHAR)='') AS no_delivered
        FROM orders
    """,
    "Date range of data": """
        SELECT MIN(order_purchase_timestamp) AS first_order,
               MAX(order_purchase_timestamp) AS last_order FROM orders
    """,
    "Order status split": """
        SELECT order_status, COUNT(*) AS orders,
               ROUND(100*COUNT(*)/SUM(COUNT(*)) OVER (),2) AS pct
        FROM orders GROUP BY order_status ORDER BY orders DESC
    """,
}

with engine.connect() as conn:
    tables = [r[0] for r in conn.execute(text("SHOW TABLES"))]
    rows = [(t, conn.execute(text(f"SELECT COUNT(*) FROM `{t}`")).scalar()) for t in tables]
    out += ["", "## Row counts", "```", pd.DataFrame(rows, columns=["table", "rows"]).to_string(index=False), "```"]
    for title, sql in CHECKS.items():
        df = pd.read_sql(text(sql), conn)
        out += ["", f"## {title}", "```", df.to_string(index=False), "```"]

(ROOT / "docs" / "data_quality_log.md").write_text("\n".join(out), encoding="utf-8")
print("log written")