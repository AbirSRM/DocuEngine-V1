# DocuEngine V-1

**Turns invoices in any of several languages into clean, validated data you can open in Excel.** No local GPU needed.

[![tests](https://github.com/AbirSRM/DocuEngine-V1/actions/workflows/tests.yml/badge.svg)](https://github.com/AbirSRM/DocuEngine-V1/actions/workflows/tests.yml)

![DocuEngine control panel](assets/screenshot.png)

![How DocuEngine works](assets/architecture.png)

---

## 📖 Overview

**DocuEngine V-1** is an invoice extraction service. Text reading and field extraction run in the cloud through the **Google Gemini API**, so it can process invoices (PDF, PNG, JPG) on a low-end machine.

A React frontend talks to a FastAPI backend, and a Celery worker does the slow AI work in the background so requests never block.

### ✨ Key Features
- **Zero Local ML Dependencies:** Uses the Gemini API for extraction, meaning no massive PyTorch models or GPU requirements.
- **Multi-Lingual Translation:** Dynamically translates extracted Japanese (and other) invoice data into English, Hindi, Spanish, French, or German.
- **Validated Output:** Checks every AI result against a **Pydantic** schema, so incomplete or malformed data is rejected instead of returned.
- **Japanese Invoice Support:** Converts era dates (令和5年10月1日 → 2023-10-01) and checks the format of invoice registration numbers.
- **CSV & JSON Exports:** Instantly download extracted line items and totals as a CSV for Excel or JSON for developers.
- **Background Processing:** Uses Celery for asynchronous background processing, Redis as a message broker, and MinIO for S3-compatible document storage.

---

## 🛠️ Architecture & Tech Stack

- **Frontend:** React + Vite, TypeScript, Vanilla CSS (Glassmorphism)
- **API Gateway:** FastAPI (Python 3.10+)
- **Task Broker:** Celery + Redis
- **Storage:** MinIO (Dockerized S3-compatible storage)
- **AI Engine:** Google Gemini (`google-genai` SDK)

---

## 💻 Local Setup & Deployment Guide

This guide will help you set up the entire stack locally. Because of its lightweight design, this runs perfectly on low-end laptops and servers.

### 1. Prerequisites
Ensure you have the following installed on your target machine:
- **Python 3.10+**
- **Node.js & npm**
- **Docker & Docker Compose** (required for MinIO storage)
- **Redis Server** (runs natively as the Celery message broker)
  - *Ubuntu/Debian:* `sudo apt install redis-server`
  - *Mac:* `brew install redis`

### 2. Clone the Repository
```bash
git clone https://github.com/AbirSRM/DocuEngine-V1.git
cd DocuEngine-V1
```

### 3. Environment Configuration
Copy the example environment file and add your Google Gemini API key.
```bash
cp .env.example .env
```
Open `.env` in your favorite editor and paste your API key:
```env
GEMINI_API_KEY="your_api_key_here"
```

### 4. Install Dependencies
We use a custom setup script to create your Python virtual environment and install all backend packages.

**Backend:**
```bash
python3 -m venv .venv
source .venv/bin/activate
python requirements.py
```

**Frontend:**
```bash
cd frontend
npm install
cd ..
```

### 5. Start the Engine (One-Click Run)
We have provided a unified shell script that will spin up the MinIO Docker container, automatically create the required S3 storage buckets, start the FastAPI server, boot the Celery workers, and launch the React frontend.

```bash
# Make sure your virtual environment is activated!
source .venv/bin/activate

# Launch the entire stack
./run.sh
```

**What this script does:**
1. Starts **MinIO** via `deploy/docker-compose.yml`.
2. Connects to MinIO and creates the `documents` bucket.
3. Starts the **FastAPI** backend (`http://localhost:8000`).
4. Starts the **Celery** worker to listen for extraction tasks.
5. Starts the **React Frontend** (`http://localhost:5173`).

---

## 🎮 How to Use the App

1. Open your browser and navigate to `http://localhost:5173`.
2. You will see the **DocuEngine Control Panel**.
3. Select your desired **Extraction Language** from the dropdown (e.g., English, Japanese, French).
4. Drag and drop your invoice (`.pdf`, `.png`, or `.jpg`) into the upload zone.
5. Click **Extract Data**.
6. Wait for the AI to process the document. Once completed, a results panel will appear.
7. You can view the extracted **Vendor Name, Totals, and Line Items** in a human-readable table.
8. Click **📊 Download CSV** to export the data for Excel, or **📥 Download JSON** for raw system data.

---

## 📡 API Reference

If you want to integrate DocuEngine into your own software, you can use the REST API directly.

### 1. Process Document
Upload a file to start an extraction task.
- **Endpoint:** `POST /api/v1/documents/process`
- **Body:** `multipart/form-data` (file and language)
- **Response:**
  ```json
  {
    "task_id": "b9658951-6c52-4bd5-b854-165ff11657e8",
    "status": "PROCESSING"
  }
  ```

### 2. Poll Task Status
Check if the AI has finished extracting data.
- **Endpoint:** `GET /api/v1/documents/{task_id}`
- **Response (When Done):**
  ```json
  {
    "task_id": "b9658951-6c52-4bd5-b854-165ff11657e8",
    "status": "SUCCESS",
    "result": {
      "vendor_name": "Trip.com",
      "total_amount": 30477.2,
      "line_items": [...]
    }
  }
  ```

### 3. Health Check
Verify that Redis, MinIO, and FastAPI are running correctly.
- **Endpoint:** `GET /api/v1/health`

---

## 🧪 Tests
The tests use a fake model, so they need no API key.
```bash
python -m pytest
```

## ⚠️ Limitations
- Uploaded documents are sent to the Google Gemini API. Check that this is acceptable before processing confidential invoices.
- Validation catches missing or malformed fields. It cannot catch a number the model misread, so review important totals.
- The default MinIO credentials and open CORS settings are for local use. Change both before deploying publicly.

---

## 🤝 Contributing
Pull requests are welcome! If you find any issues with Pydantic validation or PDF rendering, please open an issue first to discuss what you would like to change.
