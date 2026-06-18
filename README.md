# DocuMind API

Document Intelligence API for document ingestion, chunking, embedding, and semantic Q&A.

## Current Foundation

- FastAPI application entry point
- Environment-based configuration
- Async PostgreSQL database connection setup
- Health endpoint with database readiness check

## Architecture Choice

The API uses async database access. This fits the project because requests will often wait on I/O such as PostgreSQL, Redis, S3, and OpenAI API calls.

## Run Locally

Create a virtual environment, install dependencies, then start the API:

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open:

```text
http://localhost:8000
http://localhost:8000/health
http://localhost:8000/docs
```
