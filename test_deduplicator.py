from backend.app.ingestion.deduplicator import (
    deduplicate_jobs,
    normalise_url,
)

jobs = [
    {
        "title": "Junior Data Engineer",
        "company": "Example Analytics",
        "location": "Cape Town",
        "source": "Job Board A",
        "source_url": "https://example.com/jobs/123?utm_source=board",
    },
    {
        "title": "Junior Data Engineer",
        "company": "Example Analytics",
        "location": "Cape Town",
        "source": "Job Board A",
        "source_url": "https://example.com/jobs/123",
    },
    {
        "title": "Junior Data Engineer",
        "company": "Example Analytics",
        "location": "Cape Town",
        "source": "Job Board B",
        "source_url": "https://another-example.com/jobs/456",
    },
    {
        "title": "Junior Data Analyst",
        "company": "Demo Analytics",
        "location": "Johannesburg",
        "source": "Job Board A",
        "source_url": "https://example.com/jobs/789",
    },
]

unique_jobs, duplicate_jobs = deduplicate_jobs(jobs)

print("Original jobs:", len(jobs))
print("Unique jobs:", len(unique_jobs))
print("Duplicate jobs:", len(duplicate_jobs))

for job in unique_jobs:
    print("UNIQUE:", job["title"], "-", job["company"])

for job in duplicate_jobs:
    print("DUPLICATE:", job["source_url"])

print(
    "URL normalisation:",
    normalise_url("https://example.com/jobs/123?utm_source=board")
)
