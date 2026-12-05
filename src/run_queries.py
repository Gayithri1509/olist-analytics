import sys

import pandas as pd
from sqlalchemy import text

from config import ROOT, get_engine

path = ROOT / sys.argv[1]
start = int(sys.argv[2])
out_dir = ROOT / "reports" / "query_results"
out_dir.mkdir(parents=True, exist_ok=True)

blocks = [b.strip() for b in path.read_text(encoding="utf-8").split(";") if b.strip()]
engine = get_engine()
with engine.connect() as conn:
    for offset, block in enumerate(blocks):
        sql = "\n".join(l for l in block.splitlines() if not l.strip().startswith("--"))
        if not sql.strip():
            continue
        n = start + offset
        df = pd.read_sql(text(sql), conn)
        f = out_dir / f"q{n:02d}.csv"
        df.to_csv(f, index=False)
        print(f"\n=== Q{n} ({len(df)} rows) saved to {f.name}")
        print(df.head(15).to_string(index=False))