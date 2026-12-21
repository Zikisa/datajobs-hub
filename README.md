# DataJobs Hub | South African Data Careers

### South African Data Analytics & Data Engineering Job Aggregator

DataJobs Hub is a full-stack web application designed to bring South African data-related career opportunities into one searchable platform.

Built with **Python, FastAPI, PostgreSQL and React**, the application collects, processes, organises and displays job listings through a REST API and interactive web interface.

**Project status:** Active development
**Project type:** Full-stack web application
**Primary focus:** Python backend development, REST APIs, database integration and data ingestion.

---

## Application Screenshots

### DataJobs Hub Dashboard

![DataJobs Hub Dashboard](docs/screenshots/datajobs-dashboard.png)

### FastAPI Interactive API Documentation

![FastAPI Swagger UI](docs/screenshots/datajobs-api-docs.png)

---

## Project Overview

Finding relevant opportunities in South Africa's data industry can involve searching across multiple recruitment platforms.

DataJobs Hub aims to simplify job discovery by providing a centralised platform for opportunities in:

- Data Analytics
- Data Engineering
- Business Intelligence
- SQL Development
- Python Development
- Data Science
- ETL Development
- Analytics Engineering

The project also demonstrates practical full-stack development and data engineering concepts.

## Key Features

### Job Discovery

- Browse available job listings.
- Search jobs using keywords.
- Filter opportunities by location and category.
- Navigate results using pagination.
- View individual job details.

### Data Ingestion

- Collect job listings from the Adzuna API.
- Normalise incoming job information.
- Validate collected job data.
- Identify and handle duplicate listings.
- Support dry-run ingestion to inspect potential database changes.

### Backend Development

- REST API developed using FastAPI.
- SQLAlchemy database integration.
- Structured application endpoints.
- Interactive API documentation through Swagger UI.
- Database-backed job retrieval and filtering.

### Database

- PostgreSQL relational database.
- Structured data models for jobs, companies and job categories.
- Relational data organisation using SQLAlchemy.

### Frontend

- React-based user interface.
- Vite development environment.
- Integration with the FastAPI backend.
- Job search and filtering interface.

## Technology Stack

| Area | Technologies |
|---|---|
| Programming Languages | Python 3.12, JavaScript |
| Backend | FastAPI, REST APIs |
| Frontend | React, Vite, CSS |
| Database | PostgreSQL 17 |
| ORM | SQLAlchemy |
| Data Ingestion | Python, Adzuna API |
| Containerisation | Docker, Docker Compose |
| Version Control | Git, GitHub |

## System Architecture

The application follows a layered architecture in which job information is collected, processed, stored and exposed through the backend API.

```mermaid
flowchart TD
    A[Adzuna Job Source] --> B[Data Collector]
    B --> C[Data Normalisation]
    C --> D[Data Validation]
    D --> E[Duplicate Detection]
    E --> F[(PostgreSQL Database)]
    F --> G[FastAPI REST API]
    G --> H[React Frontend]
    H --> I[Job Search and Discovery]
```

## Database Design

PostgreSQL is used to persist job-related information.

The core database entities include:

| Entity | Description |
|---|---|
| Jobs | Job titles, descriptions, locations and listing information |
| Companies | Employer information associated with job listings |
| Job Categories | Classification of opportunities into relevant career categories |

SQLAlchemy provides the database interaction layer between the Python application and PostgreSQL.

## API Endpoints

The backend exposes REST endpoints for application functionality.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Application health check |
| GET | `/api/jobs` | Retrieve job listings |
| GET | `/api/jobs/{job_id}` | Retrieve an individual job |

### Job Search Example

```http
GET /api/jobs?q=SQL&page=1&page_size=10
```

The jobs endpoint supports keyword searching, location and category filtering, and pagination.

### API Documentation

FastAPI automatically generates interactive API documentation.

- Swagger UI: `http://localhost:8000/docs`
- API health: `http://localhost:8000/api/health`

## Getting Started

Follow these instructions to run DataJobs Hub locally.

### Prerequisites

Install the following:

- Python 3.12
- Node.js and npm
- Docker Desktop
- Git

### 1. Clone the Repository

```powershell
git clone https://github.com/Zikisa/datajobs-hub.git
cd datajobs-hub
```

### 2. Configure Environment Variables

Create your local environment file:

```powershell
Copy-Item .env.example .env
```

Open the root `.env` file and replace the placeholder values with your own local database and Adzuna API credentials.

The configuration includes:

- PostgreSQL database settings
- SQLAlchemy `DATABASE_URL`
- Adzuna API credentials

URL-encode special characters in the database password used inside `DATABASE_URL`.

**Security:** Never commit `.env` files, database passwords or API credentials to GitHub.

### 3. Start PostgreSQL

From the project root:

```powershell
docker compose up -d db
```

Check that the database container is running:

```powershell
docker ps
```

### 4. Set Up the Python Backend

Create a virtual environment:

```powershell
py -3.12 -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the Python dependencies:

```powershell
pip install -r backend\requirements.txt
```

Start the FastAPI application:

```powershell
python -m uvicorn app.main:app --reload --app-dir backend
```

Backend address:

`http://localhost:8000`

### 5. Set Up the React Frontend

Open a second terminal from the project root:

```powershell
cd frontend
```

Install dependencies:

```powershell
npm install
```

Start the development server:

```powershell
npm run dev
```

Frontend address:

`http://localhost:5173`

## Running Tests

The repository includes Python tests covering ingestion functionality, including:

- Data collection
- Data normalisation
- Duplicate detection
- Pipeline functionality

Run the test suite from the project root after installing the required dependencies:

```powershell
pytest
```

## Project Structure

```text
datajobs-hub/
â”‚
â”œâ”€â”€ backend/
â”‚   â”œâ”€â”€ app/
â”‚   â”‚   â”œâ”€â”€ ingestion/
â”‚   â”‚   â”‚   â”œâ”€â”€ collector.py
â”‚   â”‚   â”‚   â”œâ”€â”€ config.py
â”‚   â”‚   â”‚   â”œâ”€â”€ deduplicator.py
â”‚   â”‚   â”‚   â”œâ”€â”€ normalizer.py
â”‚   â”‚   â”‚   â”œâ”€â”€ pipeline.py
â”‚   â”‚   â”‚   â””â”€â”€ validator.py
â”‚   â”‚   â”œâ”€â”€ database.py
â”‚   â”‚   â”œâ”€â”€ main.py
â”‚   â”‚   â”œâ”€â”€ models.py
â”‚   â”‚   â”œâ”€â”€ init_db.py
â”‚   â”‚   â””â”€â”€ seed_db.py
â”‚   â””â”€â”€ requirements.txt
â”‚
â”œâ”€â”€ database/
â”‚   â””â”€â”€ init/
â”‚
â”œâ”€â”€ docs/
â”‚   â””â”€â”€ screenshots/
â”‚       â”œâ”€â”€ datajobs-dashboard.png
â”‚       â””â”€â”€ datajobs-api-docs.png
â”‚
â”œâ”€â”€ frontend/
â”‚   â”œâ”€â”€ public/
â”‚   â”œâ”€â”€ src/
â”‚   â”œâ”€â”€ package.json
â”‚   â””â”€â”€ vite.config.js
â”‚
â”œâ”€â”€ .github/
â”‚   â””â”€â”€ workflows/
â”‚       â””â”€â”€ gitleaks.yml
â”‚
â”œâ”€â”€ docker-compose.yml
â”œâ”€â”€ .env.example
â”œâ”€â”€ .gitignore
â”œâ”€â”€ test_collector.py
â”œâ”€â”€ test_deduplicator.py
â”œâ”€â”€ test_normalizer.py
â””â”€â”€ README.md
```

## Development Roadmap

DataJobs Hub is under active development.

Planned improvements include:

- Expand supported job data sources.
- Improve job categorisation and matching.
- Add automated ingestion scheduling.
- Improve data quality monitoring and validation.
- Add advanced job filtering.
- Improve frontend responsiveness and user experience.
- Expand automated backend and frontend testing.
- Introduce deployment and production configuration.

## Skills Demonstrated

This project demonstrates practical experience with:

**Python & Backend Development**
- Python application development
- FastAPI and REST API implementation
- API endpoint design
- SQLAlchemy integration

**Database Development**
- PostgreSQL
- Relational database modelling
- Database integration and querying

**Data Engineering**
- Data ingestion and ETL workflows
- Data normalisation
- Data validation
- Duplicate detection

**Full-Stack Development**
- React
- JavaScript
- Vite
- Frontend and backend integration

**Development Tools**
- Docker and Docker Compose
- Git and GitHub
- Automated security scanning

## Author

**Zikisa User Kwinana**

Junior Python Developer | Backend & Web Application Development

- GitHub: [github.com/Zikisa](https://github.com/Zikisa)
- LinkedIn: [linkedin.com/in/zikisakwinana](https://www.linkedin.com/in/zikisakwinana/)

---

DataJobs Hub is an independent portfolio project developed for educational and demonstration purposes.
