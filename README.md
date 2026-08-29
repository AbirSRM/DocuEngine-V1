# DocuEngine V-1
A production-grade, enterprise-ready Document AI & Information Extraction Engine microservice.

## Architecture
- **Frontend**: React + Vite (Glassmorphism UI)
- **API Gateway**: FastAPI
- **Queue/Broker**: Celery + Redis
- **Storage**: MinIO (S3 compatible)
- **ML Engine**: Gemini 1.5 API (Cloud-based extraction and dynamic translation)
- **Validation**: Pydantic

## Quickstart

### Prerequisites
1. Docker and Docker Compose (for Redis and MinIO)
2. Node.js and npm (for the frontend)
3. Python 3.10+ (for the backend)

### Setup & Run
1. Ensure your `.env` file has your `GEMINI_API_KEY`. (Copy from `.env.example` if needed).
2. Install Python dependencies:
   ```bash
   python requirements.py
   ```
3. Boot the full application stack (Redis, MinIO, FastAPI, Celery, and React):
   ```bash
   ./run.sh
   ```

### Endpoints
- `POST /api/v1/documents/process`: Upload a PDF/PNG/JPEG. Returns a `task_id`.
- `GET /api/v1/documents/{task_id}`: Poll for processing status. Returns extracted JSON.
- `GET /api/v1/health`: Liveness check for Redis, MinIO, and API.
