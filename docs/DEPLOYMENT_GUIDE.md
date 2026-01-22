# GCS RAG Chatbot - Deployment Guide

This guide provides step-by-step instructions for deploying the RAG Chatbot system to Google Cloud Platform using only the Google Cloud Console (no Terraform required).

## Prerequisites

- Google Cloud account with billing enabled
- OpenAI API key
- Basic familiarity with GCP Console

---

## Step 1: Create a GCP Project

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Click the project dropdown at the top
3. Click **New Project**
4. Enter project name: `rag-chatbot-demo`
5. Click **Create**
6. Wait for project creation, then select it

---

## Step 2: Enable Required APIs

1. Go to **APIs & Services** → **Library**
2. Search and enable each of these APIs:
   - **Cloud Run API**
   - **Cloud SQL Admin API**
   - **Cloud Storage API**
   - **Cloud Build API**
   - **Secret Manager API**
   - **Artifact Registry API**

Or use Cloud Shell:
```bash
gcloud services enable \
  run.googleapis.com \
  sqladmin.googleapis.com \
  storage.googleapis.com \
  cloudbuild.googleapis.com \
  secretmanager.googleapis.com \
  artifactregistry.googleapis.com
```

---

## Step 3: Create Cloud SQL PostgreSQL Instance

### 3.1 Create Instance

1. Go to **SQL** in the left menu
2. Click **Create Instance**
3. Choose **PostgreSQL**
4. Configure:
   - **Instance ID**: `rag-chatbot-db`
   - **Password**: Create a strong password (save it!)
   - **Database version**: PostgreSQL 15
   - **Region**: `us-central1`
   - **Zonal availability**: Single zone (for demo)
   
5. Under **Customize your instance**:
   - **Machine type**: Shared core, 1 vCPU, 0.614 GB
   - **Storage**: SSD, 10 GB

6. Click **Create Instance** (takes 5-10 minutes)

### 3.2 Create Database

1. Once instance is ready, click on it
2. Go to **Databases** tab
3. Click **Create Database**
4. Name: `rag_chatbot`
5. Click **Create**

### 3.3 Enable pgvector Extension

1. Go to **Cloud Shell** (top right icon)
2. Connect to database:
```bash
gcloud sql connect rag-chatbot-db --user=postgres --database=rag_chatbot
```
3. Enter your password when prompted
4. Run:
```sql
CREATE EXTENSION IF NOT EXISTS vector;
```
5. Create tables (copy from `database/schema.sql`)
6. Exit with `\q`

### 3.4 Note Connection Name

1. Go to instance **Overview**
2. Copy **Connection name** (format: `project:region:instance`)
   - Example: `rag-chatbot-demo:us-central1:rag-chatbot-db`

---

## Step 4: Create Cloud Storage Bucket

1. Go to **Cloud Storage** → **Buckets**
2. Click **Create**
3. Configure:
   - **Name**: `rag-chatbot-demo-pdfs` (must be globally unique)
   - **Location**: `us-central1`
   - **Storage class**: Standard
   - **Access control**: Uniform

4. Click **Create**

---

## Step 5: Store Secrets

1. Go to **Security** → **Secret Manager**
2. Click **Create Secret**

### 5.1 OpenAI API Key
- **Name**: `openai-api-key`
- **Secret value**: Your OpenAI API key
- Click **Create**

### 5.2 JWT Secret Key
- **Name**: `jwt-secret-key`
- **Secret value**: Generate a random string (e.g., `openssl rand -hex 32`)
- Click **Create**

---

## Step 6: Deploy Backend to Cloud Run

### 6.1 Upload Code

1. Open **Cloud Shell**
2. Clone or upload your code:
```bash
# Option 1: Clone from git
git clone <your-repo-url>
cd gcs_rag_system

# Option 2: Upload via Cloud Shell editor
# Click "Open Editor" and upload files
```

### 6.2 Build Backend Image

```bash
cd backend

# Build the image
gcloud builds submit --tag gcr.io/$(gcloud config get-value project)/rag-backend
```

### 6.3 Deploy to Cloud Run

1. Go to **Cloud Run** in Console
2. Click **Create Service**
3. Select **Deploy one revision from an existing container image**
4. Click **Select** and choose:
   - `gcr.io/YOUR_PROJECT/rag-backend`

5. Configure:
   - **Service name**: `rag-chatbot-backend`
   - **Region**: `us-central1`

6. Under **CPU allocation and pricing**:
   - Select **CPU is only allocated during request processing**

7. Under **Autoscaling**:
   - **Minimum instances**: 0
   - **Maximum instances**: 2

8. Under **Ingress**:
   - Select **Allow all traffic**

9. Under **Authentication**:
   - Select **Allow unauthenticated invocations**

10. Expand **Container, Networking, Security**

### 6.4 Configure Container

- **Container port**: 8080
- **Memory**: 1 GiB
- **CPU**: 1

### 6.5 Add Environment Variables

Click **Add Variable** for each:

| Name | Value |
|------|-------|
| `GCP_PROJECT_ID` | `rag-chatbot-demo` |
| `GCS_BUCKET_NAME` | `rag-chatbot-demo-pdfs` |
| `DATABASE_URL` | `postgresql+asyncpg://postgres:YOUR_PASSWORD@/rag_chatbot?host=/cloudsql/PROJECT:us-central1:rag-chatbot-db` |

### 6.6 Add Secrets

Click **Reference a Secret**:
1. Secret: `openai-api-key`, Version: `latest`, Env var: `OPENAI_API_KEY`
2. Secret: `jwt-secret-key`, Version: `latest`, Env var: `SECRET_KEY`

### 6.7 Add Cloud SQL Connection

Under **Connections**:
1. Click **Add Connection**
2. Select your Cloud SQL instance: `rag-chatbot-db`

### 6.8 Deploy

Click **Create** and wait for deployment (~2-3 minutes)

**Save the URL** (e.g., `https://rag-chatbot-backend-xxxxx-uc.a.run.app`)

---

## Step 7: Deploy Frontend to Cloud Run

### 7.1 Build Frontend Image

```bash
cd frontend

# Build with backend URL as argument
gcloud builds submit \
  --tag gcr.io/$(gcloud config get-value project)/rag-frontend \
  --build-arg VITE_API_URL=https://YOUR-BACKEND-URL.run.app
```

### 7.2 Deploy to Cloud Run

1. Go to **Cloud Run**
2. Click **Create Service**
3. Select container: `gcr.io/YOUR_PROJECT/rag-frontend`
4. Configure:
   - **Service name**: `rag-chatbot-frontend`
   - **Region**: `us-central1`
   - **Minimum instances**: 0
   - **Maximum instances**: 2
   - **Allow unauthenticated**
5. Container settings:
   - **Port**: 8080
   - **Memory**: 256 MiB

6. Click **Create**

---

## Step 8: Test the Deployment

### 8.1 Access the Frontend

1. Get the frontend URL from Cloud Run
2. Open in browser
3. Login with: `admin` / `admin123`

### 8.2 Test the Flow

1. **Upload a PDF**: Go to Upload page, select a PDF file
2. **Ingest the PDF**: Click the "Ingest" button
3. **Chat**: Go to Chat page, ask a question about your PDF
4. **View History**: Check the History page

### 8.3 Verify API

Visit: `https://YOUR-BACKEND-URL/docs` for API documentation

---

## Step 9: Run Demo Scripts

From Cloud Shell or local machine:

```bash
cd scripts
pip install -r requirements.txt

# Setup demo
python demo_setup.py --url https://YOUR-BACKEND-URL.run.app

# Load test
python load_test.py --url https://YOUR-BACKEND-URL.run.app --users 5 --requests 10

# Autoscaling demo
python autoscaling_demo.py --url https://YOUR-BACKEND-URL.run.app
```

---

## Monitoring & Debugging

### View Logs

1. Go to **Cloud Run** → Select service
2. Click **Logs** tab
3. Filter by severity if needed

### View Metrics

1. Go to **Cloud Run** → Select service
2. Click **Metrics** tab
3. View: Request count, Latency, Instance count

### Database Queries

```bash
gcloud sql connect rag-chatbot-db --user=postgres --database=rag_chatbot

# Check tables
\dt

# Count records
SELECT COUNT(*) FROM users;
SELECT COUNT(*) FROM pdfs;
SELECT COUNT(*) FROM embeddings;
SELECT COUNT(*) FROM chat_history;
```

---

## Cleanup (Optional)

To avoid ongoing charges:

```bash
# Delete Cloud Run services
gcloud run services delete rag-chatbot-backend --region=us-central1
gcloud run services delete rag-chatbot-frontend --region=us-central1

# Delete Cloud SQL instance
gcloud sql instances delete rag-chatbot-db

# Delete Storage bucket
gsutil rm -r gs://rag-chatbot-demo-pdfs

# Delete container images
gcloud container images delete gcr.io/YOUR_PROJECT/rag-backend
gcloud container images delete gcr.io/YOUR_PROJECT/rag-frontend

# Delete secrets
gcloud secrets delete openai-api-key
gcloud secrets delete jwt-secret-key
```

---

## Troubleshooting

### Backend won't start

1. Check Cloud Run logs
2. Verify DATABASE_URL format
3. Ensure Cloud SQL connection is added
4. Check secrets are properly referenced

### Can't connect to database

1. Verify Cloud SQL is running
2. Check password in DATABASE_URL
3. Ensure pgvector extension is installed

### Frontend can't reach backend

1. Verify VITE_API_URL during build
2. Check CORS settings in backend
3. Ensure backend allows unauthenticated access

### OpenAI errors

1. Verify API key is correct
2. Check you have API credits
3. Review rate limits

---

## Cost Optimization Tips

1. **Set min instances to 0** - Only pay when receiving requests
2. **Use smallest Cloud SQL tier** - Upgrade later if needed
3. **Monitor usage** - Set up billing alerts
4. **Delete unused resources** - Clean up test deployments

---

## Next Steps for Production

1. **Add custom domain** - Configure Cloud Run domain mapping
2. **Enable HTTPS** - Already included with Cloud Run
3. **Set up CI/CD** - Use Cloud Build triggers
4. **Add monitoring** - Set up Cloud Monitoring alerts
5. **Implement backup** - Enable Cloud SQL automated backups
6. **Security hardening** - Review IAM permissions, enable VPC
