
from pathlib import Path
import sys

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import engine
from app.models import Company, JobCategory, Job


CATEGORIES = [
    "Data Analytics",
    "Data Engineering",
    "Business Intelligence",
    "Data Science",
    "Analytics Engineering",
    "Database Development",
    "SQL Development",
    "ETL Development",
    "Power BI Development",
    "Machine Learning",
    "Data Architecture",
    "Data Governance",
]


DEMO_JOBS = [
    {
        "title": "Junior Data Analyst",
        "company": "Demo Analytics",
        "location": "Cape Town",
        "category": "Data Analytics",
        "employment_type": "Full-time",
        "work_mode": "Hybrid",
        "skills": ["SQL", "Power BI", "Excel"],
    },
    {
        "title": "Junior Data Engineer",
        "company": "Demo Technologies",
        "location": "Johannesburg",
        "category": "Data Engineering",
        "employment_type": "Full-time",
        "work_mode": "On-site",
        "skills": ["Python", "SQL", "BigQuery"],
    },
    {
        "title": "Power BI Developer",
        "company": "Demo Business Intelligence",
        "location": "Remote - South Africa",
        "category": "Business Intelligence",
        "employment_type": "Contract",
        "work_mode": "Remote",
        "skills": ["Power BI", "DAX", "SQL"],
    },
    {
        "title": "Data Scientist",
        "company": "Demo Data Labs",
        "location": "Pretoria",
        "category": "Data Science",
        "employment_type": "Full-time",
        "work_mode": "Hybrid",
        "skills": ["Python", "Machine Learning", "SQL"],
    },
]


def seed_database():
    with Session(engine) as session:
        # Insert categories if they do not already exist
        for category_name in CATEGORIES:
            existing = session.scalar(
                select(JobCategory).where(
                    JobCategory.name == category_name
                )
            )

            if not existing:
                session.add(JobCategory(name=category_name))

        session.flush()

        # Insert demo companies and jobs
        for item in DEMO_JOBS:
            company = session.scalar(
                select(Company).where(
                    Company.name == item["company"]
                )
            )

            if not company:
                company = Company(name=item["company"])
                session.add(company)
                session.flush()

            category = session.scalar(
                select(JobCategory).where(
                    JobCategory.name == item["category"]
                )
            )

            source = "DataJobs Hub Demo"
            source_url = (
                "demo://"
                + item["company"].lower().replace(" ", "-")
                + "/"
                + item["title"].lower().replace(" ", "-")
            )

            existing_job = session.scalar(
                select(Job).where(
                    Job.source == source,
                    Job.source_url == source_url,
                )
            )

            if not existing_job:
                job = Job(
                    title=item["title"],
                    company=company,
                    category=category,
                    location=item["location"],
                    employment_type=item["employment_type"],
                    work_mode=item["work_mode"],
                    skills=item["skills"],
                    source=source,
                    source_url=source_url,
                    description="Demonstration listing for DataJobs Hub. Not a real vacancy.",
                )
                session.add(job)

        session.commit()

        print("Database seeding completed!")
        print("Categories:", session.query(JobCategory).count())
        print("Companies:", session.query(Company).count())
        print("Jobs:", session.query(Job).count())


if __name__ == "__main__":
    seed_database()
