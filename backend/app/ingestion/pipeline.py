import logging
from urllib.parse import urlsplit

from sqlalchemy import select, func
from sqlalchemy.orm import joinedload

from app.database import SessionLocal
from app.models import Company, Job, JobCategory

from .config import get_enabled_sources, TARGET_LOCATIONS
from .collector import collect_all_sources
from .normalizer import normalise_job
from .deduplicator import (
    deduplicate_jobs,
    is_duplicate,
)


logger = logging.getLogger(__name__)



def is_south_african_job(job):
    """Keep verified South African listings and recognized local locations."""

    country = (job.get("country") or "").strip().lower()

    if country == "south africa":
        return True

    location = (job.get("location") or "").strip().lower()

    allowed_locations = {
        item.lower() for item in TARGET_LOCATIONS
    }

    if location in allowed_locations:
        return True

    recognized_locations = (
        "cape town",
        "johannesburg",
        "pretoria",
        "durban",
        "paarl",
        "soweto",
        "gqeberha",
        "port elizabeth",
        "east london",
        "bloemfontein",
        "polokwane",
        "mbombela",
        "nelspruit",
        "george",
        "stellenbosch",
        "sandton",
        "midrand",
        "remote - south africa",
        "south africa",
    )

    return any(
        place in location
        for place in recognized_locations
    )


def has_required_fields(job):
    """Check fields required by the database model."""
    required_fields = [
        "title",
        "company",
        "location",
        "source",
        "source_url",
    ]

    if not all(job.get(field) for field in required_fields):
        return False

    try:
        parsed = urlsplit(job["source_url"])
        return parsed.scheme == "https" and bool(parsed.netloc)
    except ValueError:
        return False


def database_job_to_dict(job):
    """Convert an existing database job for duplicate comparison."""
    return {
        "title": job.title,
        "company": job.company.name,
        "location": job.location,
        "source": job.source,
        "source_url": job.source_url,
    }


def find_company(db, company_name):
    return db.scalar(
        select(Company).where(
            func.lower(Company.name) == company_name.lower()
        )
    )


def find_category(db, category_name):
    return db.scalar(
        select(JobCategory).where(
            func.lower(JobCategory.name) == category_name.lower()
        )
    )


def process_records(db, raw_records, dry_run=True):
    """Normalise, validate, deduplicate and optionally save job records."""

    summary = {
        "collected": len(raw_records),
        "normalised": 0,
        "outside_target": 0,
        "invalid": 0,
        "duplicates": 0,
        "unknown_categories": 0,
        "inserted": 0,
        "would_insert": 0,
        "dry_run": dry_run,
    }

    normalised_jobs = []

    for raw_job in raw_records:
        job = normalise_job(raw_job)

        if not job["title"]:
            summary["invalid"] += 1
            continue

        summary["normalised"] += 1

        if not is_south_african_job(job):
            summary["outside_target"] += 1
            continue

        if not has_required_fields(job):
            summary["invalid"] += 1
            continue

        normalised_jobs.append(job)

    unique_jobs, batch_duplicates = deduplicate_jobs(
        normalised_jobs
    )

    summary["duplicates"] += len(batch_duplicates)

    existing_jobs = db.scalars(
        select(Job)
        .options(joinedload(Job.company))
    ).all()

    existing_records = [
        database_job_to_dict(job)
        for job in existing_jobs
    ]

    for job in unique_jobs:
        if is_duplicate(job, existing_records):
            summary["duplicates"] += 1
            continue

        company = find_company(db, job["company"])
        category = find_category(db, job["category"])

        if category is None:
            summary["unknown_categories"] += 1
            continue

        if dry_run:
            summary["would_insert"] += 1
            continue

        if company is None:
            company = Company(name=job["company"])
            db.add(company)
            db.flush()

        new_job = Job(
            title=job["title"],
            company_id=company.id,
            category_id=category.id,
            location=job["location"],
            employment_type=job["employment_type"],
            work_mode=job["work_mode"],
            description=job["description"],
            skills=job["skills"],
            source=job["source"],
            source_url=job["source_url"],
            date_posted=job["date_posted"],
            is_active=True,
        )

        db.add(new_job)
        db.flush()

        existing_records.append(job)
        summary["inserted"] += 1
        
    if not dry_run:
        db.commit()

    return summary


def run_ingestion(dry_run=True):
    """Run the complete collection and database pipeline."""

    sources = get_enabled_sources()

    if not sources:
        logger.warning(
            "No approved sources are enabled. "
            "Add verified sources before collecting jobs."
        )

        return {
            "collected": 0,
            "inserted": 0,
        "would_insert": 0,
            "dry_run": dry_run,
            "message": "No enabled sources configured.",
        }

    raw_records = collect_all_sources(sources)

    db = SessionLocal()

    try:
        summary = process_records(
            db,
            raw_records,
            dry_run=dry_run,
        )

        return summary

    except Exception:
        db.rollback()
        logger.exception("Ingestion pipeline failed")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    result = run_ingestion(dry_run=True)

    print("\nDataJobs Hub ingestion summary")
    for key, value in result.items():
        print(f"{key}: {value}")

