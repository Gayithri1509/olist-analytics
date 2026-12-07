import os

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.types import TEXT, VARCHAR

from config import RAW_DIR, get_engine

FILES = {
    "customers": "olist_customers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "product_category_name_translation": "product_category_name_translation.csv",
}


def col_type(c):
    if "comment" in c:
        return TEXT()
    if c.endswith("_id") or c.endswith("_unique_id"):
        return VARCHAR(64)
    if "city" in c or "category_name" in c:
        return VARCHAR(100)
    return VARCHAR(40)


server = create_engine(URL.create(
    "mysql+pymysql", username=os.getenv("DB_USER"), password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"), port=int(os.getenv("DB_PORT", 3306))))
with server.begin() as conn:
    conn.execute(text(f"CREATE DATABASE IF NOT EXISTS `{os.getenv('DB_NAME')}`"))

engine = get_engine()
for table, fname in FILES.items():
    df = pd.read_csv(RAW_DIR / fname, dtype=str, encoding="utf-8-sig")
    df.to_sql(table, engine, if_exists="replace", index=False,
              dtype={c: col_type(c) for c in df.columns}, chunksize=20000)
    print(f"{table}: {len(df)} rows")