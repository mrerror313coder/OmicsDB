# Deployment Guide

This project no longer uses the Serverless Framework / AWS deployment path. Use Docker for local development and choose your preferred hosting platform for production deployment.

## Required environment variables

- `MONGODB_URI` — MongoDB connection string for production (MongoDB Atlas)
- `JWT_SECRET` — Strong secret for signing JWTs (set in environment)
- `ALPHAGENOME_API_KEY` — (Optional) API key for Alphagenome if you integrate that service

## Docker local development

Build and run services with docker-compose:

```bash
docker compose build
docker compose up
```

This will expose:
- Backend: http://localhost:8000
- Frontend: http://localhost:5173
