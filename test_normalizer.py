from backend.app.ingestion.normalizer import normalise_job

sample_job = {
    "title": "Junior Data Engineer",
    "company": "Example Analytics",
    "location": "Cape Town, South Africa",
    "description": (
        "We need Python, SQL, BigQuery and Power BI skills. "
        "This is a full-time hybrid position."
    ),
    "employment_type": "Full-time",
    "work_mode": "Hybrid",
    "source": "Test Source",
    "source_url": "https://example.com/jobs/123",
    "date_posted": "2026-11-25T08:00:00Z",
}

job = normalise_job(sample_job)

for field, value in job.items():
    print(f"{field}: {value}")
