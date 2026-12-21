from sqlalchemy import text
from app.database import engine

with engine.connect() as conn:
    rows = conn.execute(
        text("""
            SELECT column_name, is_nullable
            FROM information_schema.columns
            WHERE table_name = 'jobs'
              AND column_name IN ('employment_type', 'work_mode')
            ORDER BY column_name
        """)
    ).all()

    for row in rows:
        print(row)