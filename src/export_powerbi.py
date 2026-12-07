import numpy as np
import pandas as pd
from sqlalchemy import text

from config import PROCESSED_DIR, get_engine

out = PROCESSED_DIR / "powerbi"
out.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(PROCESSED_DIR / "orders_analysis.csv",
                 parse_dates=["purchase_ts", "delivered_ts", "estimated_ts"])
df["purchase_month"] = df["purchase_ts"].dt.to_period("M").dt.to_timestamp()
df["is_net"] = (~df["order_status"].isin(["canceled", "unavailable"])).astype(int)
df["is_low_review"] = np.where(df["review_score"].isna(), np.nan, (df["review_score"] <= 2).astype(float))
df["delay_bucket"] = pd.cut(df["delay_days"], [-9999, 0, 3, 7, 14, 9999],
                            labels=["1 on time", "2 late 1-3d", "3 late 4-7d", "4 late 8-14d", "5 late 15d+"])
df["dispatch_bucket"] = pd.cut(df["approval_to_carrier_days"], [-9999, 1, 3, 7, 9999],
                               labels=["1 within 1d", "2 within 2-3d", "3 within 4-7d", "4 over 7d"])
df["route"] = np.where(df["seller_state"].isna(), "unknown",
                       np.where(df["seller_state"] == df["customer_state"], "same state", "cross state"))
df.to_csv(out / "orders.csv", index=False)

eng = get_engine()
pd.read_sql(text("SELECT * FROM v_seller_performance"), eng).to_csv(out / "seller_performance.csv", index=False)
pd.read_sql(text("SELECT * FROM v_customer_summary"), eng).to_csv(out / "customer_summary.csv", index=False)
print("orders:", len(df))
print("saved to", out)