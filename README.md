# DataJobs Hub

A South African Data Analytics and Data Engineering job aggregation platform.

## Project Objective

DataJobs Hub collects, processes, categorises and displays
Data Analytics and Data Engineering job opportunities
from multiple approved job sources.

## Technology Stack

- Python 3.12
- FastAPI
- React
- PostgreSQL
- Docker
- JavaScript
- Git

## Initial Job Categories

- Data Analyst
- Junior Data Analyst
- Data Engineer
- Junior Data Engineer
- Business Intelligence Analyst
- Power BI Developer
- Data Scientist
- Analytics Engineer
- SQL Developer
- ETL Developer

## Project Architecture

Job Sources -> Data Ingestion -> ETL Pipeline
-> PostgreSQL -> FastAPI -> React Dashboard

## Development Setup

### Backend

cd backend

py -3.12 -m venv .venv

.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt

uvicorn app.main:app --reload

### Frontend

cd frontend

npm install

npm run dev

### Database

From the project root:

docker compose up -d db

## API Documentation

http://localhost:8000/docs

## Frontend

http://localhost:5173

## Project Status

Phase 1: Project setup and infrastructure.
