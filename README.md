# StudyMatch

A full-stack web application for discovering, filtering and comparing Computer Science-related master's programs at German TU9 universities.

## Project Overview

StudyMatch helps prospective students explore university programs by providing structured and comparable information collected from official university websites.

The project combines a Python-based data pipeline, a PostgreSQL database, a REST API built with FastAPI, and a responsive React frontend.

StudyMatch is an independently developed portfolio project focusing on full-stack development, data processing, automated testing and software engineering.

## Features

- Web scraping and structured data extraction from official university websites.
- Data collection from nine TU9 universities.
- Dataset containing 18 master's programs.
- Program search, filtering and sorting.
- Individual program detail pages.
- Side-by-side comparison of up to three programs.
- Responsive desktop, tablet and mobile layouts.
- Loading, error and empty states.
- REST API with interactive Swagger documentation.
- Automated backend, frontend and end-to-end testing.

## Screenshots

### Home Page

![Home Page](docs/screenshots/home.png)

### Program List

![Program List](docs/screenshots/program-list.png)

### Program Detail

![Program Detail](docs/screenshots/program-detail.png)

### Program Comparison

![Program Comparison](docs/screenshots/comparison.png)

## Technology Stack

| Layer | Technologies |
|---|---|
| Data Pipeline | Python, Requests, BeautifulSoup |
| Database | PostgreSQL, SQLAlchemy |
| Backend | FastAPI, Pydantic, Uvicorn |
| Frontend | React, TypeScript, Vite, CSS |
| Backend Testing | Pytest |
| Frontend Testing | Vitest, React Testing Library, MSW |
| End-to-End Testing | Playwright |
| Infrastructure | Docker, Docker Compose |
| Version Control | Git, GitHub |

## System Architecture

The application consists of the following layers:

1. Data Pipeline — retrieves and parses university program information from official websites.
2. Database — stores structured university and program records in PostgreSQL.
3. Backend API — provides REST endpoints through FastAPI and SQLAlchemy.
4. Frontend — allows users to search, filter, inspect and compare programs.

Official university websites → Python data pipeline → PostgreSQL → FastAPI REST API → React frontend

## Database and Data Sources

StudyMatch currently covers nine TU9 universities:

- RWTH Aachen University
- Technische Universität Berlin
- Technische Universität Braunschweig
- Technische Universität Darmstadt
- Technische Universität Dresden
- Leibniz Universität Hannover
- Karlsruhe Institute of Technology (KIT)
- Technical University of Munich (TUM)
- University of Stuttgart

Each program record contains information such as the program name, degree, teaching language, ECTS credits, duration, start semester, admission type and application deadline.

Source URLs and last-checked timestamps are stored to support data transparency and traceability.

## Project Structure

| Directory or file | Description |
|---|---|
| `src/studymatch/` | Python backend and data pipeline |
| `src/studymatch/api/` | REST API endpoints |
| `src/studymatch/db/` | Database configuration |
| `src/studymatch/pipeline/` | Data collection and processing |
| `src/studymatch/schemas/` | API data schemas |
| `frontend/` | React and TypeScript application |
| `frontend/src/` | Frontend source code |
| `frontend/e2e/` | Playwright end-to-end tests |
| `tests/` | Backend and pipeline tests |
| `data/raw/` | Raw website data |
| `docker-compose.yml` | PostgreSQL container configuration |
| `pyproject.toml` | Python project configuration |
| `requirements.txt` | Python dependencies |

## Installation and Setup

### Prerequisites

- Python 3.13
- Node.js and npm
- Docker and Docker Compose
- Git

### 1. Clone the repository

```bash
git clone https://github.com/MeilingHe/studymatch.git
cd studymatch
```

### 2. Create a Python virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install backend dependencies

```bash
python -m pip install -r requirements.txt
python -m pip install -e .
```

### 4. Configure environment variables

```bash
cp src/studymatch/.env.example src/studymatch/.env
cp frontend/.env.example frontend/.env
```

Configure the PostgreSQL credentials in
`src/studymatch/.env`.

Ensure that `DATABASE_URL` matches the PostgreSQL
username, password, database name and port.

The frontend API base URL should be:

```dotenv
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

### 5. Start PostgreSQL

```bash
docker compose --env-file src/studymatch/.env up -d
```

### 6. Initialize the database

```bash
python -m studymatch.db.init_db
```

### 7. Populate the database

```bash
python -m studymatch.pipeline.uni_stuttgart
python -m studymatch.pipeline.tum
python -m studymatch.pipeline.tu_dresden
python -m studymatch.pipeline.tu_darmstadt
python -m studymatch.pipeline.tu_braunschweig
python -m studymatch.pipeline.tu_berlin
python -m studymatch.pipeline.rwth_aachen
python -m studymatch.pipeline.luh
python -m studymatch.pipeline.kit
```

The initial dataset contains nine universities
and 18 master's programs.

### 8. Start the backend

```bash
python -m uvicorn studymatch.main:app --reload
```

Swagger UI: http://localhost:8000/docs

### 9. Start the frontend

Open a separate terminal:

```bash
cd frontend
npm ci
npm run dev
```

Frontend: http://localhost:5173

### 10. Run automated tests

Backend tests, from the project root:

```bash
python -m pytest -v
```

Frontend tests, from the frontend directory:

```bash
npm run test:run
```

End-to-end tests:

```bash
npx playwright install chromium firefox webkit
npm run test:e2e
```

Ensure that the backend and frontend servers are
running as required by the Playwright configuration.

### 11. Production build

```bash
npm run lint
npm run build
npm run preview
```

Production preview: http://localhost:4173

### Local Services

| Service | Address |
|---|---|
| PostgreSQL | localhost:5432 |
| FastAPI | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| React development server | http://localhost:5173 |
| Production preview | http://localhost:4173 |


## API Documentation

The REST API provides the following endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/programs` | Retrieve, search and filter programs |
| GET | `/api/v1/programs/{id}` | Retrieve program details |
| GET | `/api/v1/programs/compare` | Compare selected programs |
| GET | `/api/v1/universities` | Retrieve universities |
| GET | `/api/v1/universities/{id}` | Retrieve university details |

Interactive API documentation is available through Swagger UI.

## Automated Testing

StudyMatch includes automated tests at multiple levels:

- Data pipeline and parser testing.
- Backend API testing.
- Frontend API unit testing.
- React component testing.
- Frontend integration testing.
- Browser-based end-to-end testing.

The project uses Pytest, Vitest, React Testing Library, Mock Service Worker and Playwright.

## Limitations

StudyMatch is currently a portfolio MVP rather than a production service.

The dataset is limited to 18 Computer Science-related master's programs across nine TU9 universities.

University program information may change over time. Users should always consult the linked official university websites before making application decisions.

## Development Roadmap

- [x] Phase 1 — Data Pipeline
- [x] Phase 2 — Backend API
- [x] Phase 3 — Frontend
- [ ] Phase 4 — Engineering
- [ ] Phase 5 — AI/RAG

Future development will focus on engineering quality, automation, maintainability and AI-powered functionality.