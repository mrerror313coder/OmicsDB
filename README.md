# OmicsDB — Cloud-Integrated Genomic Data Warehouse & ETL Analytics Engine

[![integration](https://github.com/<OWNER>/<REPO>/actions/workflows/integration.yml/badge.svg)](https://github.com/<OWNER>/<REPO>/actions/workflows/integration.yml)

> Continuous Integration: runs migrations, seeds DB, inserts sample logs, runs ETL, and executes the test suite.


OmicsDB is a hybrid data platform designed to bridge external genomic data sources (via the AlphaGenome API) and local analytical environments. It automates acquisition, staging, ETL processing, and presentation of genomic sequences and metadata.

## Project goals
- Real-time acquisition from AlphaGenome API
- Live cloud storage of raw JSON logs in MongoDB Atlas
- Automated ETL pipeline to transform and load cleaned records into PostgreSQL
- Graph-based relationship mapping using Neo4j
- Simple Streamlit UI for search and visualization

## Getting started (local dev)
1. Create a Python venv and install backend dependencies:
   ```bash
   python -m venv .venv
   .\.venv\Scripts\activate
   pip install -r backend/requirements.txt
   ```
2. Create `.env` from `.env.example` and set:
   - `MONGODB_URI` — MongoDB connection string
   - `POSTGRES_URI` — PostgreSQL connection string
   - `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD` — Neo4j credentials
   - `ALPHAGENOME_API_KEY` — AlphaGenome API key
   - `JWT_SECRET` — secret for signing JWTs

3. Start the FastAPI backend:
   ```bash
   uvicorn backend.app.main:app --reload --port 8000
   ```

4. Run with Docker Compose (recommended for full stack locally):
   ```bash
   docker compose up --build
   ```

### Docker troubleshooting & verification (Windows)
If `docker` is not recognized or services fail to come up, follow these steps:

1. Check Docker installation
   - Run `docker --version` and `docker compose version`. Install Docker Desktop (Windows) if missing.
   - If using WSL2 backend, ensure WSL2 is installed and running (https://docs.docker.com/desktop/windows/wsl/).

2. Start the Compose stack
   ```powershell
   docker compose up --build -d
   docker compose ps
   docker compose logs -f backend
   ```

3. Verify services
   - Backend health: `curl http://localhost:8000/health` (should return `{ "status": "ok" }`).
   - MongoDB: connect with `mongosh mongodb://localhost:27017` or check logs: `docker compose logs mongo`.
   - Postgres: `psql postgresql://postgres:postgres@localhost:5432/omicsdb` or check logs: `docker compose logs postgres`.
   - Neo4j: open http://localhost:7474 in your browser (default user `neo4j`, password `pass`).

4. Common issues
   - "docker not recognized": Docker Desktop not installed or PATH not set.
   - "port already in use": stop conflicting service or change port mapping in `docker-compose.yml`.
   - Containers crash on start: check `docker compose logs <service>` for stack traces.

5. Running ETL & Streamlit
   - Run ETL once: `python backend/scripts/etl.py --run-once` (when Postgres & Mongo are up).
   - Open Streamlit UI: http://localhost:8501 (if using the provided service).

6. Migrations & seeding
   - Apply DB migrations and seed sample data (convenience wrapper):
     ```bash
     python backend/scripts/setup_db.py
     ```
   - Or run steps separately:
     ```bash
     python backend/scripts/run_migrations.py
     python backend/scripts/seed_db.py
     ```

   - Troubleshooting tips:
     - Ensure `POSTGRES_URI` is set (see `.env.example`).
     - If you use Docker Compose, you can run the readiness script to apply migrations and seed inside the backend container:
       ```powershell
       .\scripts\check_and_run.ps1 -RunMigrations -Seed
       ```

7. Quick readiness & ETL helper (Windows PowerShell)
   - Run the helper script to start services, wait for the backend health endpoint, and optionally run ETL:
     ```powershell
     .\scripts\check_and_run.ps1           # start services and wait for backend
     .\scripts\check_and_run.ps1 -RunEtl   # also run ETL once inside backend container
     ```
   - The script performs basic checks and prints service logs if a service fails to become healthy.

8. Run ETL manually (example):
   ```bash
   python backend/scripts/etl.py --run-once
   ```

5. Run the Streamlit UI (optional):
   ```bash
   pip install streamlit
   streamlit run streamlit_app/app.py
   ```

## Architecture
Phase 1: Ingestion — API client fetches raw gene/protein records from AlphaGenome and saves raw logs to MongoDB.
Phase 2: Staging — MongoDB acts as a scalable data lake for raw, unprocessed logs.
Phase 3: Processing — ETL scripts extract, validate and transform raw documents, then load to PostgreSQL. They also push relationship edges to Neo4j.
Phase 4: Presentation — Streamlit UI provides search, charts, and network graphs of gene relationships.

## Tools & Technologies
- Python 3.9+
- AlphaGenome API / NCBI (data source)
- MongoDB Atlas (NoSQL Live Server)
- PostgreSQL (analytical DB)
- Neo4j (graph relationships)
- Pandas for transformation
- Streamlit for the UI

## Development notes
- The repository is intentionally minimalistic: non-related cloud provider artifacts (AWS/Serverless, GitHub Pages) have been removed.
- See `backend/scripts/etl.py` for the ETL flow and `backend/app/alphagenome.py` for the API client.

---

If you'd like, I can scaffold the PostgreSQL schema and seed scripts next.