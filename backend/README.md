# Backend — ADBMS

Quick local setup

1. Create and activate a virtual environment:

```bash
python -m venv .venv
. .venv/Scripts/activate   # Windows PowerShell/CMD: .\.venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install -r backend/requirements.txt
```

3. Create a `.env` file based on `.env.example` and set `MONGODB_URI` (or leave empty to use in-memory fallback).

4. Run the app for development:

```bash
uvicorn backend.app.main:app --reload --port 8000
```

Tests & linting

```bash
pytest
pip install flake8 mypy
flake8 backend --max-line-length=120
mypy backend --ignore-missing-imports
```

Deployment

- The project no longer uses Serverless/AWS. For deployment, use Docker or your preferred hosting platform. Ensure `MONGODB_URI` and (if used) `ALPHAGENOME_API_KEY` are set in your environment.
