from datetime import date

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Company, Job, JobCategory
from app.ingestion.pipeline import process_records


TEST_SOURCE = "Inactive Duplicate Test"
TEST_URL = "https://example.com/test/inactive-job-001"
TEST_COMPANY = "Inactive Test Company"


db = SessionLocal()

try:
    # Find or temporarily create the test company.
    company = db.scalar(
        select(Company).where(
            Company.name == TEST_COMPANY
        )
    )

    if company is None:
        company = Company(name=TEST_COMPANY)
        db.add(company)
        db.flush()

    # Find the seeded Data Engineering category.
    category = db.scalar(
        select(JobCategory).where(
            JobCategory.name == "Data Engineering"
        )
    )

    if category is None:
        raise RuntimeError("Data Engineering category not found.")

    # Create an inactive job for duplicate testing.
    existing_job = db.scalar(
        select(Job).where(
            Job.source == TEST_SOURCE,
            Job.source_url == TEST_URL,
        )
    )

    if existing_job is None:
        existing_job = Job(
            title="Junior Data Engineer",
            company_id=company.id,
            category_id=category.id,
            location="Cape Town",
            employment_type="Full-time",
            work_mode="Hybrid",
            description="Inactive duplicate test listing.",
            skills=["Python", "SQL", "BigQuery"],
            source=TEST_SOURCE,
            source_url=TEST_URL,
            date_posted=date(2026, 11, 25),
            is_active=False,
        )
        db.add(existing_job)
    else:
        existing_job.is_active = False

    db.flush()

    # Submit the same job to the ingestion pipeline.
    candidate = {
        "title": "Junior Data Engineer",
        "company": TEST_COMPANY,
        "location": "Cape Town",
        "description": "Python, SQL and BigQuery required.",
        "employment_type": "Full-time",
        "work_mode": "Hybrid",
        "source": TEST_SOURCE,
        "source_url": TEST_URL,
        "date_posted": "2026-11-25",
    }

    result = process_records(
        db,
        [candidate],
        dry_run=True,
    )

    print("\nINACTIVE JOB DUPLICATE TEST")

    for key, value in result.items():
        print(f"{key}: {value}")

    print(
        "\nInactive job detected as duplicate:",
        result["duplicates"] == 1
    )

finally:
    # Undo every database change made by this test.
    db.rollback()
    db.close()