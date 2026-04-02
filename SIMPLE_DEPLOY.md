# Simple GCP Deployment - Supply Chain AI Agent

## Quick Deploy (5 commands)

```bash
# 1. Set your project
export PROJECT_ID="your-gcp-project-id"
gcloud config set project $PROJECT_ID

# 2. Enable APIs
gcloud services enable run.googleapis.com artifactregistry.googleapis.com secretmanager.googleapis.com

# 3. Create secrets
echo "your_gemini_api_key" | gcloud secrets create GEMINI_API_KEY --data-file=-
echo "your_langsmith_key" | gcloud secrets create LANGSMITH_API_KEY --data-file=-

# 4. Build and deploy
gcloud run deploy supply-chain-agent \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --set-secrets="GEMINI_API_KEY=GEMINI_API_KEY:latest,LANGSMITH_API_KEY=LANGSMITH_API_KEY:latest" \
  --memory 2Gi \
  --port 8000

# 5. Done! Get URL
gcloud run services describe supply-chain-agent --region us-central1 --format="value(status.url)"
```

That's it! No script needed.