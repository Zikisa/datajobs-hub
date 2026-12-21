DataJobs Hub 🇿🇦

South African Data Analytics & Data Engineering Job Aggregator

DataJobs Hub is a full-stack web application designed to bring South African data-related career opportunities into one searchable platform.

The application combines a Python FastAPI backend, PostgreSQL database and React frontend to collect, process, organise and display job listings.

Project status: Active development
Primary focus: Backend development, REST APIs, database integration and data ingestion.

## Application Screenshots

### DataJobs Hub Dashboard

![DataJobs Hub Dashboard](docs/screenshots/datajobs-dashboard.png)

### FastAPI Interactive API Documentation

![DataJobs Hub API Documentation](docs/screenshots/datajobs-api-docs.png)

---

Project Overview

Finding relevant entry-level and experienced opportunities in South Africa's data industry can involve searching across multiple platforms.

DataJobs Hub aims to simplify this process by providing a centralised platform for discovering opportunities in:

Data Analytics

Data Engineering

Business Intelligence

SQL Development

Python Development

Data Science

ETL Development

Analytics Engineering

The project is also a practical demonstration of full-stack application development and data engineering concepts.

Key Features

Job Discovery

Browse available job listings.

Search jobs using keywords.

Filter opportunities by location and category.

Navigate results using pagination.

View individual job details.

Data Ingestion

Collect job listings from the Adzuna source.

Normalise incoming job information.

Identify and handle duplicate listings.

Validate collected job data.

Support dry-run ingestion to inspect potential database changes.

Backend & Database

REST API developed using FastAPI.

PostgreSQL relational database.

SQLAlchemy database integration.

Structured data models for jobs, companies and job categories.

API documentation through Swagger UI.

Frontend

React-based user interface.

Vite development environment.

Integration with the FastAPI backend.

Technology Stack

Area

Technologies

Programming

Python 3.12, JavaScript

Backend

FastAPI, REST APIs

Frontend

React, Vite, CSS

Database

PostgreSQL 17

ORM

SQLAlchemy

Data Ingestion

Python, Adzuna API

Containerisation

Docker, Docker Compose

Version Control

Git, GitHub

System Architecture

flowchart TD
    A[Adzuna Job Source] --> B[Data Collector]
    B --> C[Data Normalisation]
    C --> D[Data Validation]
    D --> E[Duplicate Detection]
    E --> F[PostgreSQL Database]
    F --> G[FastAPI REST API]
    G --> H[React Frontend]
    H --> I[Job Search and Discovery]

Database Design

The application uses PostgreSQL to persist job-related information.

Core database entities include:

Jobs: Job titles, descriptions, locations and related listing information.

Companies: Employer information associated with job listings.

Job Categories: Classification of opportunities into relevant data career categories.

SQLAlchemy provides the database interaction layer between the Python application and PostgreSQL.

API Endpoints

The backend exposes REST endpoints for application functionality.

Method

Endpoint

Purpose

GET

/api/health

Application health check

GET

/api/jobs

Retrieve job listings

GET

/api/jobs/{job_id}

Retrieve an individual job

Job Search Example

GET /api/jobs?q=SQL&page=1&page_size=10

The jobs endpoint supports keyword searching, location and category filtering, and pagination.

API Documentation

FastAPI automatically generates interactive API documentation.

Swagger UI: http://localhost:8000/docs

API health: http://localhost:8000/api/health

Getting Started

Prerequisites

Install the following:

Python 3.12

Node.js and npm

Docker Desktop

Git

1. Clone the repository

git clone https://github.com/Zikisa/datajobs-hub.git
cd datajobs-hub

2. Configure environment variables

Copy the example environment file:

Copy-Item .env.example .env

Open the root .env file and replace the placeholder values with your own local database and Adzuna credentials.

The configuration includes:

PostgreSQL database settings

SQLAlchemy DATABASE_URL

Adzuna API credentials

URL-encode special characters in the database password used inside DATABASE_URL.

Security: Never commit .env files, database passwords or API credentials to GitHub.

3. Start PostgreSQL

From the project root:

docker compose up -d db

Check the container:

docker ps

4. Set up the Python backend

From the project root:

py -3.12 -m venv .venv

.\.venv\Scripts\Activate.ps1

pip install -r backend\requirements.txt

Start the FastAPI application:

python -m uvicorn app.main:app --reload --app-dir backend

Backend address:

http://localhost:8000

5. Set up the React frontend

Open a second terminal:

cd frontend

npm install

npm run dev

Frontend address:

http://localhost:5173

Running Tests

The repository includes Python tests for the ingestion components, including:

Data collection

Data normalisation

Duplicate detection

Pipeline functionality

Run the test suite from the project root after installing the required dependencies:

pytest

Project Structure

datajobs-hub/
│
├── backend/
│   ├── app/
│   │   ├── ingestion/
│   │   │   ├── collector.py
│   │   │   ├── config.py
│   │   │   ├── deduplicator.py
│   │   │   ├── normalizer.py
│   │   │   ├── pipeline.py
│   │   │   └── validator.py
│   │   │
│   │   ├── database.py
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── init_db.py
│   │   └── seed_db.py
│   │
│   └── requirements.txt
│
├── database/
│   └── init/
│
├── frontend/
│   ├── public/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
│
├── docker-compose.yml
├── test_collector.py
├── test_deduplicator.py
├── test_normalizer.py
├── .gitignore
└── README.md

Development Roadmap

The project is under active development.

Planned improvements include:

Expand supported job data sources.

Improve job categorisation and matching.

Add automated ingestion scheduling.

Improve data quality monitoring and validation.

Add advanced job filtering.

Improve frontend responsiveness and user experience.

Add automated backend and frontend testing.

Introduce deployment and production configuration.

What This Project Demonstrates

DataJobs Hub demonstrates practical experience in:

Python backend development.

REST API design and implementation.

PostgreSQL database integration.

Relational data modelling.

ETL and data ingestion workflows.

Data normalisation and deduplication.

Full-stack application development.

Docker-based development environments.

Git and GitHub version control.

Author

Zikisa User Kwinana

Junior Python Developer | Backend & Web Application Development

GitHub: github.com/Zikisa

LinkedIn: linkedin.com/in/zikisakwinana

DataJobs Hub is an independent portfolio project developed for educational and demonstration purposes.