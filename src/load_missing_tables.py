import pandas as pd
from sqlalchemy.types import VARCHAR, Float

from config import RAW_DIR, get_engine

engine = get_engine()

TABLES = {
    "geolocation": {
        "file": "olist_geolocation_dataset.csv",
        "dtype_read": {"geolocation_zip_code_prefix": str},
        "dtype_sql": {
            "geolocation_zip_code_prefix": VARCHAR(10),
            "geolocation_lat": Float(),
            "geolocation_lng": Float(),
            "geolocation_city": VARCHAR(100),
            "geolocation_state": VARCHAR(5),
        },
    },
    "product_category_name_translation": {
        "file": "product_category_name_translation.csv",
        "dtype_read": {},
        "dtype_sql": {
            "product_category_name": VARCHAR(100),
            "product_category_name_english": VARCHAR(100),
        },
    },
}

for table, cfg in TABLES.items():
    path = RAW_DIR / cfg["file"]
    total = 0
    first = True
    for chunk in pd.read_csv(
        path, dtype=cfg["dtype_read"], encoding="utf-8-sig", chunksize=50000
    ):
        chunk.to_sql(
            table,
            engine,
            if_exists="replace" if first else "append",
            index=False,
            dtype=cfg["dtype_sql"],
        )
        first = False
        total += len(chunk)
    print(f"{table}: loaded {total} rows")