# RAG Chatbot Demo Setup Guide

This guide will help you set up and run the demo version of the RAG chatbot system **without requiring a credit card** or full GCP billing account.

## 🎯 Demo Features

- ✅ **Local PDF Storage** - No GCS required
- ✅ **PostgreSQL + pgvector** - Local or Docker database
- ✅ **Google Gemini LLM** - Via Vertex AI (free tier available)
- ✅ **Full Authentication** - Admin + User roles
- ✅ **Complete RAG Pipeline** - Upload → Ingest → Query → History

---

## 📋 Prerequisites

1. **Python 3.11+**
2. **Node.js 18+** (for frontend)
3. **PostgreSQL 15+** with pgvector extension
4. **Google Cloud Account** (for Gemini LLM - free tier available)

---

## 🚀 Quick Start

### Step 1: Set Up PostgreSQL with pgvector

#### Option A: Using Docker (Recommended)

```bash
# Run PostgreSQL with pgvector
docker run -d \
  --name rag-postgres \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=password \
  -e POSTGRES_DB=rag_chatbot \
  -p 5432:5432 \
  pgvector/pgvector:pg16

# Wait for it to start, then initialize schema
docker exec -i rag-postgres psql -U postgres -d rag_chatbot < database/schema.sql
```

#### Option B: Local PostgreSQL

```sql
-- Connect to PostgreSQL and run:
CREATE DATABASE rag_chatbot;
\c rag_chatbot
CREATE EXTENSION IF NOT EXISTS vector;

-- Then run database/schema.sql
```

### Step 2: Set Up Google Cloud (for Gemini LLM)

1. **Create a GCP Project** (if you don't have one):
   - Go to [Google Cloud Console](https://console.cloud.google.com)
   - Create a new project
   - Note the Project ID

2. **Enable Vertex AI API**:
   ```bash
   gcloud services enable aiplatform.googleapis.com
   ```

3. **Create a Service Account**:
   ```bash
   # Create service account
   gcloud iam service-accounts create rag-demo \
     --display-name="RAG Demo Service Account"

   # Grant Vertex AI User role
   gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
     --member="serviceAccount:rag-demo@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
     --role="roles/aiplatform.user"

   # Download key
   gcloud iam service-accounts keys create ./backend/service-account.json \
     --iam-account=rag-demo@YOUR_PROJECT_ID.iam.gserviceaccount.com
   ```

4. **Vertex AI Free Tier**: 
   - Gemini API offers generous free quotas
   - See: [Vertex AI Pricing](https://cloud.google.com/vertex-ai/pricing)

### Step 3: Configure Backend

```bash
cd backend

# Create .env file from example
cp .env.example .env

# Edit .env with your values:
```

**Edit `backend/.env`**:
```env
# Database
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/rag_chatbot

# Local Storage (Demo Mode)
USE_LOCAL_STORAGE=true
LOCAL_PDF_STORAGE_PATH=./pdf_storage

# Google Cloud (for Gemini)
GCP_PROJECT_ID=your-actual-project-id
GCP_LOCATION=us-central1
GOOGLE_APPLICATION_CREDENTIALS=./service-account.json

# Gemini Models
GEMINI_MODEL=gemini-1.5-flash
EMBEDDING_MODEL=text-embedding-004

# JWT Secret (change for production!)
SECRET_KEY=your-secret-key-here
```

### Step 4: Install & Run Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
.\venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Run backend
uvicorn app.main:app --reload --port 8080
```

✅ Backend running at: http://localhost:8080
✅ API Docs: http://localhost:8080/docs

### Step 5: Install & Run Frontend

```bash
cd frontend

# Install dependencies
npm install

# Run dev server
npm run dev
```

✅ Frontend running at: http://localhost:5173

---

## 🧪 Testing the Demo

### Default Users

| Username | Password | Role |
|----------|----------|------|
| admin | admin123 | Admin |
| demo | demo123 | User |

### Demo Workflow

1. **Login**: Use `demo` / `demo123`
2. **Upload PDF**: Go to Upload page, select a PDF
3. **Ingest**: Click "Ingest" to process the PDF
4. **Chat**: Ask questions about the PDF content
5. **History**: View conversation history

### Admin Functions

1. Login as `admin` / `admin123`
2. Access Admin panel
3. List users, reset passwords

---

## 📁 Project Structure (Demo)

```
gcs_rag_system/
├── backend/
│   ├── app/
│   │   ├── config.py          # Configuration
│   │   ├── main.py            # FastAPI app
│   │   ├── models/            # SQLAlchemy models
│   │   ├── routers/           # API endpoints
│   │   ├── schemas/           # Pydantic schemas
│   │   └── services/
│   │       ├── local_storage_service.py  # Local PDF storage
│   │       ├── embedding_service.py      # Embeddings (Vertex AI)
│   │       └── rag_service.py           # RAG + Gemini
│   ├── pdf_storage/           # Local PDF files
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── src/
│   └── package.json
└── database/
    └── schema.sql
```

---

## 🔄 Switching to Production (GCS)

When ready for production:

1. **Enable GCS**:
   ```env
   USE_LOCAL_STORAGE=false
   GCS_BUCKET_NAME=your-bucket-name
   ```

2. **Update services** to use `GCSService` instead of `LocalStorageService`

3. **Deploy to Cloud Run** using the provided Dockerfiles

---

## 🐛 Troubleshooting

### Database Connection Error
```bash
# Check PostgreSQL is running
docker ps  # If using Docker
# Or check local service

# Verify connection
psql -U postgres -h localhost -d rag_chatbot
```

### Vertex AI Authentication Error
```bash
# Verify credentials
gcloud auth application-default print-access-token

# Check service account
cat backend/service-account.json | head
```

### pgvector Extension Error
```sql
-- Make sure pgvector is installed
CREATE EXTENSION IF NOT EXISTS vector;

-- Check it's loaded
SELECT * FROM pg_extension WHERE extname = 'vector';
```

### PDF Upload Fails
```bash
# Check pdf_storage folder exists and is writable
ls -la backend/pdf_storage/
```

---

## 📊 Load Testing (Optional)

```bash
cd scripts

# Run simple load test with 3 concurrent users
python load_test.py --users 3 --queries 5
```

---

## 🎬 Demo Script for Client

1. **Show Login Page**: Explain authentication
2. **Login as Demo User**: Upload a sample PDF
3. **Ingest PDF**: Show chunking/embedding process
4. **Ask Questions**: Demonstrate RAG responses
5. **Show Admin Panel**: User management
6. **Show API Docs**: FastAPI swagger UI
7. **Explain Scalability**: "This can be deployed to Cloud Run with GCS"

---

## 📝 Notes

- **No credit card required** for this demo setup
- **Free tier** covers most Vertex AI usage for demos
- **Local storage** simulates GCS functionality
- **Same code** can switch to GCS for production
