#!/bin/bash

# Define colors for output
BLUE='\033[1;34m'
GREEN='\033[1;32m'
RED='\033[1;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo -e "${BLUE}[DocuEngine Run] Starting the Lightweight Invoice Extractor...${NC}"

# 1. Check for .env file
if [ ! -f "$ROOT_DIR/.env" ]; then
    echo -e "${RED}[Error] .env file not found. Please create one with GEMINI_API_KEY.${NC}"
    exit 1
fi

# 2. Check for virtual environment
if [ ! -d "$ROOT_DIR/.venv" ]; then
    echo -e "${RED}[Error] .venv not found. Please run 'python requirements.py' first.${NC}"
    exit 1
fi

# 3. Start MinIO via Docker Compose (Redis runs natively)
echo -e "${BLUE}[DocuEngine Run] Starting MinIO (storage)...${NC}"
docker compose -f "$ROOT_DIR/deploy/docker-compose.yml" up -d
if [ $? -ne 0 ]; then
    echo -e "${RED}[Error] Failed to start MinIO. Is Docker running?${NC}"
    exit 1
fi
echo -e "${GREEN}MinIO started. Waiting for it to be ready...${NC}"
sleep 4

# 4. Create the MinIO bucket via Python (avoids needing mc image)
echo -e "${BLUE}[DocuEngine Run] Creating MinIO 'documents' bucket...${NC}"
"$ROOT_DIR/.venv/bin/python" - <<'PYEOF'
import boto3
from botocore.exceptions import ClientError
import time

s3 = boto3.client(
    's3',
    endpoint_url='http://localhost:9000',
    aws_access_key_id='minioadmin',
    aws_secret_access_key='minioadminpassword'
)

max_retries = 15
for attempt in range(max_retries):
    try:
        s3.create_bucket(Bucket='documents')
        print("  Bucket 'documents' created.")
        break
    except ClientError as e:
        if e.response['Error']['Code'] in ('BucketAlreadyExists', 'BucketAlreadyOwnedByYou'):
            print("  Bucket 'documents' already exists.")
            break
        else:
            print(f"  Warning: {e}")
            break
    except Exception as e:
        if attempt < max_retries - 1:
            print(f"  MinIO not ready yet, retrying in 2 seconds... ({attempt+1}/{max_retries})")
            time.sleep(2)
        else:
            print(f"  Failed to connect to MinIO after {max_retries} attempts: {e}")
PYEOF

# Trap to clean up on exit
trap 'echo -e "${YELLOW}Stopping all services...${NC}"; kill $(jobs -p) 2>/dev/null; docker compose -f "$ROOT_DIR/deploy/docker-compose.yml" stop' EXIT

# 5. Activate virtual environment
echo -e "${BLUE}[DocuEngine Run] Activating Virtual Environment...${NC}"
source "$ROOT_DIR/.venv/bin/activate"

# 6. Start Backend Services
echo -e "${BLUE}[DocuEngine Run] Starting FastAPI Backend and Celery Worker...${NC}"

uvicorn src.api.main:app --host 0.0.0.0 --port 8000 > "$ROOT_DIR/api.log" 2>&1 &
API_PID=$!
echo -e "${GREEN}FastAPI started (PID: $API_PID). Logs in api.log${NC}"

"$ROOT_DIR/.venv/bin/celery" -A src.workers.celery_app worker --loglevel=info > "$ROOT_DIR/worker.log" 2>&1 &
WORKER_PID=$!
echo -e "${GREEN}Celery Worker started (PID: $WORKER_PID). Logs in worker.log${NC}"

# 7. Start Frontend
echo -e "${BLUE}[DocuEngine Run] Starting React Frontend at http://localhost:5173 ...${NC}"
if [ -d "$ROOT_DIR/frontend" ]; then
    cd "$ROOT_DIR/frontend" || exit
    npm run dev
else
    echo -e "${YELLOW}Frontend directory not found. Backend running at port 8000.${NC}"
    wait
fi
