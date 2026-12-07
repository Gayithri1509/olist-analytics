import subprocess
import sys

from config import ROOT

PY = sys.executable
STEPS = [
    ("1 load raw tables", [PY, "src/load_raw_tables.py"]),
    ("2 clean: orders", [PY, "src/run_sql.py", "sql/02_clean/01_create_clean_tables.sql"]),
    ("3 clean: reviews, products, geolocation", [PY, "src/run_sql.py", "sql/02_clean/02_create_remaining_clean_tables.sql"]),
    ("4 flag timestamp issues", [PY, "src/run_sql.py", "sql/02_clean/03_flag_timestamp_issues.sql"]),
    ("5 view: orders_enriched", [PY, "src/run_sql.py", "sql/03_views/01_v_orders_enriched.sql"]),
    ("6 view: customer_summary", [PY, "src/run_sql.py", "sql/03_views/02_v_customer_summary.sql"]),
    ("7 view: seller_performance", [PY, "src/run_sql.py", "sql/03_views/03_v_seller_performance.sql"]),
    ("8 export analysis dataset", [PY, "src/export_analysis_dataset.py"]),
    ("9 data quality log", [PY, "src/dq_checks.py"]),
    ("10 export Power BI files", [PY, "src/export_powerbi.py"]),
    ("11 tests", [PY, "-m", "pytest", "-q"]),
]

for name, cmd in STEPS:
    print(f"\n>>> {name}")
    subprocess.run(cmd, cwd=ROOT, check=True)
print("\nPipeline finished OK")