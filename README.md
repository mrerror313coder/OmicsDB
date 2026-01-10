# OmicsDB — Cloud-Integrated Genomic Data Warehouse & ETL Analytics Engine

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

5. Run ETL (example):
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