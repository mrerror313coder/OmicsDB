# ADBMS Project (Serverless + FastAPI + React)

This repository is a scaffold for the ADBMS project using free/dev-friendly options by default:

- Backend: FastAPI (Python) + Mangum for AWS Lambda
- Frontend: React (Vite)
- Database: MongoDB Atlas (M0 free tier) or local MongoDB for development
- Auth: Amazon Cognito (free tier for development)
- Deployment: Serverless (AWS Lambda + API Gateway) with GitHub Actions for CI

## Quick start (local dev)

1. Backend
   - Create a Python venv and install dependencies:
     python -m venv .venv
     .\.venv\Scripts\activate
     pip install -r backend/requirements.txt
   - Create `.env` based on `.env.example` and set MONGODB_URI for local/Atlas
   - Start the app:
     uvicorn backend.app.main:app --reload --port 8000

2. Frontend
   - cd frontend
   - npm install
   - npm run dev

## Notes
- This scaffold contains placeholders for Cognito integration and Serverless config.
- The initial commit is local. I can create the GitHub repo and push if you provide repo name and token or run `gh repo create` locally.

---

Refer to the `infrastructure/README.md` for deployment steps and cost-control practices.