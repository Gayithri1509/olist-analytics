import sys
from pathlib import Path

from sqlalchemy import text

from config import ROOT, get_engine

path = ROOT / sys.argv[1]
statements = [s.strip() for s in path.read_text(encoding="utf-8").split(";") if s.strip()]
engine = get_engine()
with engine.begin() as conn:
    for i, s in enumerate(statements, 1):
        conn.execute(text(s))
        print(f"statement {i}/{len(statements)} ok")