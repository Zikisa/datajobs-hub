from app.database import SessionLocal
from app.ingestion.pipeline import process_records

sample_jobs = [
    {
        "title": "Junior Data Analyst",
        "company": "Demo Analytics",
        "location": "Cape Town",
        "description": "SQL and Power BI required.",
        "employment_type": "Full-time",
        "work_mode": "Hybrid",
        "source": "Pipeline Test",
        "source_url": "https://example.com/test/duplicate-analyst",
        "date_posted": "2026-11-25",
    },
    {
        "title": "Junior Data Engineer",
        "company": "Pipeline Test Company",
        "location": "Cape Town",
        "description": "Python, SQL and BigQuery required.",
        "employment_type": "Full-time",
        "work_mode": "Hybrid",
        "source": "Pipeline Test",
        "source_url": "https://example.com/test/new-engineer",
        "date_posted": "2026-11-25",
    },
]

db = SessionLocal()

try:
    result = process_records(
        db,
        sample_jobs,
        dry_run=True,
    )

    print("\nDATABASE PIPELINE TEST")
    for key, value in result.items():
        print(f"{key}: {value}")

finally:
    db.close()
