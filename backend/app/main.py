
from fastapi import FastAPI, Query, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import select, or_, cast, Text, func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Job, Company, JobCategory


app = FastAPI(
    title="DataJobs Hub API",
    description="South African Data Analytics and Data Engineering Job Aggregator",
    version="0.4.0"
)


# Allow the React frontend to communicate with FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Convert a database job into the API response format

def serialize_job(job: Job):
    return {
        "id": job.id,
        "title": job.title,
        "company": job.company.name,
        "location": job.location,
        "category": job.category.name,
        "employment_type": job.employment_type,
        "work_mode": job.work_mode,
        "description": job.description or "",
        "skills": job.skills or [],
        "source": job.source,
        "source_url": job.source_url,
        "date_posted": (
            job.date_posted.isoformat()
            if job.date_posted else None
        ),
        "date_collected": (
            job.date_collected.isoformat()
            if job.date_collected else None
        )
    }



@app.get("/")
def root():
    return {
        "application": "DataJobs Hub",
        "message": "Welcome to DataJobs Hub API",
        "version": "0.4.0"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "application": "DataJobs Hub",
        "environment": "development"
    }


# Retrieve, search, filter and paginate jobs
@app.get("/api/jobs")
def get_jobs(
    q: str = Query(default="", description="Search job titles, companies or skills"),
    location: str = Query(default="", description="Filter by location"),
    category: str = Query(default="", description="Filter by job category"),
    page: int = Query(default=1, ge=1, description="Page number"),
    page_size: int = Query(default=10, ge=1, le=100, description="Jobs per page"),
    db: Session = Depends(get_db)
):
    statement = (
        select(Job)
        .join(Job.company)
        .join(Job.category)
        .where(Job.is_active.is_(True))
    )

    # Search job titles, company names and skills
    if q.strip():
        search_term = f"%{q.strip()}%"

        statement = statement.where(
            or_(
                Job.title.ilike(search_term),
                Company.name.ilike(search_term),
                cast(Job.skills, Text).ilike(search_term)
            )
        )

    # Filter by location
    if location.strip():
        statement = statement.where(
            Job.location.ilike(f"%{location.strip()}%")
        )

    # Filter by category
    if category.strip():
        statement = statement.where(
            JobCategory.name.ilike(f"%{category.strip()}%")
        )

    # Count matching jobs before pagination
    total = db.scalar(
        select(func.count()).select_from(
            statement.order_by(None).subquery()
        )
    ) or 0

    # Calculate pagination
    offset = (page - 1) * page_size

    # Retrieve the requested page
    jobs = db.scalars(
        statement
        .order_by(Job.id)
        .offset(offset)
        .limit(page_size)
    ).all()

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
        "jobs": [serialize_job(job) for job in jobs]
    }


# Retrieve one job by its database ID
@app.get("/api/jobs/{job_id}")
def get_job(
    job_id: int,
    db: Session = Depends(get_db)
):
    job = db.scalar(
        select(Job)
        .where(
            Job.id == job_id,
            Job.is_active.is_(True)
        )
    )

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    return serialize_job(job)
