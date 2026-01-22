# GCS RAG Chatbot System

A demonstration RAG (Retrieval-Augmented Generation) chatbot system deployed on Google Cloud Platform. This system allows users to upload PDF documents, process them into searchable embeddings, and ask questions that are answered using the document content combined with OpenAI's language models.

## 🎯 Features

- **PDF Upload & Storage**: Upload PDFs to Google Cloud Storage
- **Document Processing**: Automatic chunking and embedding generation with LangChain
- **RAG-based Q&A**: Ask questions and get answers based on your documents
- **User Authentication**: Admin and User roles with JWT authentication
- **Admin Panel**: User management and password reset capabilities
- **Chat History**: Full conversation history tracking
- **Autoscaling**: Cloud Run deployment with automatic scaling (0-2 instances)
- **Responsive UI**: Mobile-friendly React frontend

## 🏗️ Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│                 │     │                 │     │                 │
│  React Frontend │────▶│  FastAPI Backend│────▶│  Cloud SQL      │
│  (Cloud Run)    │     │  (Cloud Run)    │     │  (PostgreSQL)   │
│                 │     │                 │     │  + pgvector     │
└─────────────────┘     └────────┬────────┘     └─────────────────┘
                                 │
                    ┌────────────┼────────────┐
                    │            │            │
                    ▼            ▼            ▼
              ┌──────────┐ ┌──────────┐ ┌──────────┐
              │   GCS    │ │  OpenAI  │ │ LangChain│
              │  Bucket  │ │   API    │ │          │
              └──────────┘ └──────────┘ └──────────┘
```

## 📁 Project Structure

```
gcs_rag_system/
├── backend/                 # FastAPI Backend
│   ├── app/
│   │   ├── main.py         # Application entry point
│   │   ├── config.py       # Configuration settings
│   │   ├── database.py     # Database connection
│   │   ├── models/         # SQLAlchemy models
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── services/       # Business logic
│   │   └── routers/        # API endpoints
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/               # React Frontend
│   ├── src/
│   │   ├── components/    # Reusable components
│   │   ├── pages/         # Page components
│   │   ├── services/      # API client
│   │   └── store/         # State management
│   ├── Dockerfile
│   └── package.json
├── database/              # Database schemas
│   └── schema.sql
├── scripts/               # Demo & testing scripts
│   ├── load_test.py
│   ├── autoscaling_demo.py
│   └── demo_setup.py
├── docker-compose.yml     # Local development
└── cloudbuild.yaml        # CI/CD configuration
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 20+
- Docker & Docker Compose
- Google Cloud account with billing enabled
- OpenAI API key

### Local Development

1. **Clone and setup environment**:
```bash
cd gcs_rag_system

# Backend setup
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your credentials

# Frontend setup
cd ../frontend
npm install
cp .env.example .env
```

2. **Start with Docker Compose**:
```bash
# From project root
docker-compose up -d

# Backend: http://localhost:8080
# Frontend: http://localhost:3000
# API Docs: http://localhost:8080/docs
```

3. **Or run services individually**:
```bash
# Terminal 1 - Backend
cd backend
uvicorn app.main:app --reload --port 8080

# Terminal 2 - Frontend
cd frontend
npm run dev
```

### Demo Credentials

- **Admin**: `admin` / `admin123`
- **User**: `demo` / `demo123`

## ☁️ Google Cloud Deployment

### Step 1: Set Up GCP Project

1. Create a new GCP project or use existing one
2. Enable required APIs:
   - Cloud Run API
   - Cloud SQL Admin API
   - Cloud Storage API
   - Cloud Build API

```bash
gcloud services enable \
  run.googleapis.com \
  sqladmin.googleapis.com \
  storage.googleapis.com \
  cloudbuild.googleapis.com
```

### Step 2: Create Cloud SQL Instance

1. Go to **Cloud SQL** in GCP Console
2. Click **Create Instance** → **PostgreSQL**
3. Configure:
   - Instance ID: `rag-chatbot-db`
   - Password: Set a secure password
   - Region: `us-central1` (or your preferred)
   - Machine type: `db-f1-micro` (for demo)
   - Storage: 10GB SSD

4. After creation, connect and run schema:
```bash
# Connect via Cloud Shell
gcloud sql connect rag-chatbot-db --user=postgres

# In psql, run the schema
\i database/schema.sql
```

### Step 3: Create GCS Bucket

```bash
gsutil mb -l us-central1 gs://YOUR_PROJECT_ID-rag-pdfs
```

### Step 4: Store Secrets

```bash
# Create secrets in Secret Manager
echo -n "your-openai-api-key" | gcloud secrets create openai-api-key --data-file=-
echo -n "your-jwt-secret-key" | gcloud secrets create jwt-secret-key --data-file=-
```

### Step 5: Deploy Backend to Cloud Run

```bash
cd backend

# Build and push image
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/rag-backend

# Deploy to Cloud Run
gcloud run deploy rag-chatbot-backend \
  --image gcr.io/YOUR_PROJECT_ID/rag-backend \
  --region us-central1 \
  --platform managed \
  --allow-unauthenticated \
  --add-cloudsql-instances YOUR_PROJECT_ID:us-central1:rag-chatbot-db \
  --set-env-vars "DATABASE_URL=postgresql+asyncpg://postgres:PASSWORD@/rag_chatbot?host=/cloudsql/YOUR_PROJECT_ID:us-central1:rag-chatbot-db" \
  --set-env-vars "GCP_PROJECT_ID=YOUR_PROJECT_ID" \
  --set-env-vars "GCS_BUCKET_NAME=YOUR_PROJECT_ID-rag-pdfs" \
  --set-secrets "OPENAI_API_KEY=openai-api-key:latest" \
  --set-secrets "SECRET_KEY=jwt-secret-key:latest" \
  --min-instances 0 \
  --max-instances 2 \
  --memory 1Gi
```

### Step 6: Deploy Frontend to Cloud Run

```bash
cd frontend

# Build with backend URL
gcloud builds submit \
  --tag gcr.io/YOUR_PROJECT_ID/rag-frontend \
  --build-arg VITE_API_URL=https://rag-chatbot-backend-xxxxx.run.app

# Deploy
gcloud run deploy rag-chatbot-frontend \
  --image gcr.io/YOUR_PROJECT_ID/rag-frontend \
  --region us-central1 \
  --platform managed \
  --allow-unauthenticated \
  --min-instances 0 \
  --max-instances 2 \
  --memory 256Mi
```

## 🧪 Demo & Testing

### Run Demo Setup

```bash
cd scripts
pip install -r requirements.txt

# Setup demo users
python demo_setup.py --url https://your-backend-url.run.app
```

### Load Testing

```bash
# Simulate 10 users with 20 requests each
python load_test.py --url https://your-backend-url.run.app --users 10 --requests 20
```

### Autoscaling Demo

```bash
# Watch Cloud Run scale from 0 to 2 instances
python autoscaling_demo.py --url https://your-backend-url.run.app
```

## 📊 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/auth/register` | POST | Register new user |
| `/auth/login` | POST | Login and get token |
| `/auth/me` | GET | Get current user |
| `/pdf/upload` | POST | Upload PDF to GCS |
| `/pdf/ingest` | POST | Process PDF into embeddings |
| `/pdf/list` | GET | List user's PDFs |
| `/chat/ask` | POST | Ask a question (RAG) |
| `/chat/history` | GET | Get chat history |
| `/admin/users` | GET | List all users (admin) |
| `/admin/reset-password` | POST | Reset user password (admin) |
| `/admin/stats` | GET | Get system statistics (admin) |

## 🔒 Security Considerations

- JWT tokens expire after 60 minutes
- Passwords are hashed with bcrypt
- Cloud SQL uses private IP (no public access)
- GCS bucket requires authentication
- CORS configured for specific origins
- Input validation with Pydantic

## 💰 Cost Estimation (Demo)

| Service | Specification | Est. Monthly Cost |
|---------|---------------|-------------------|
| Cloud Run (Backend) | 0-2 instances, 1GB RAM | ~$5-15 |
| Cloud Run (Frontend) | 0-2 instances, 256MB RAM | ~$2-5 |
| Cloud SQL | db-f1-micro, 10GB | ~$10 |
| Cloud Storage | 1GB storage | ~$0.02 |
| OpenAI API | ~1000 requests | ~$5-10 |
| **Total** | | **~$25-40/month** |

*Note: Actual costs depend on usage. Cloud Run bills only when processing requests.*

## 🛠️ Customization Guide

### Adding New Features

The codebase uses a "vibe coding" style for easy modification:

1. **Add new endpoint**: Create route in `backend/app/routers/`
2. **Add new page**: Create component in `frontend/src/pages/`
3. **Modify styles**: Edit `frontend/src/index.css` (Tailwind classes)
4. **Change RAG behavior**: Modify `backend/app/services/rag_service.py`

### Environment Variables

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | PostgreSQL connection string |
| `GCP_PROJECT_ID` | Google Cloud project ID |
| `GCS_BUCKET_NAME` | Cloud Storage bucket name |
| `OPENAI_API_KEY` | OpenAI API key |
| `SECRET_KEY` | JWT signing key |
| `OPENAI_MODEL` | LLM model (default: gpt-4o-mini) |
| `EMBEDDING_MODEL` | Embedding model (default: text-embedding-3-small) |

## 📝 License

MIT License - Feel free to use this for your projects!

## 🤝 Support

For questions or issues:
1. Check the API docs at `/docs`
2. Review Cloud Run logs in GCP Console
3. Check Cloud SQL connection status

---

**Built for demonstration purposes** - Ready to scale for production with additional security hardening and monitoring.
