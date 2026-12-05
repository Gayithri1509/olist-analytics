from sqlalchemy import text

from config import get_engine

engine = get_engine()
with engine.connect() as conn:
    print("Database:", conn.execute(text("SELECT DATABASE()")).scalar())
    tables = [r[0] for r in conn.execute(text("SHOW TABLES"))]
    for t in tables:
        n = conn.execute(text(f"SELECT COUNT(*) FROM `{t}`")).scalar()
        print(f"{t}: {n} rows")