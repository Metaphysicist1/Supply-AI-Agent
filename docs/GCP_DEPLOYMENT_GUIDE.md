# GCP Deployment Guide - Supply Chain AI Agent

## Architecture Overview

This guide will deploy your Supply Chain AI Agent to Google Cloud Platform using:
- **Cloud Run** - Containerized FastAPI backend
- **Cloud SQL (PostgreSQL)** - Database for storing agent state and results
- **Artifact Registry** - Container image storage
- **Cloud Build** - CI/CD pipeline
- **IAM** - Security and access management
- **Cloud Monitoring** - Observability

## Prerequisites

1. **Google Cloud Account** with billing enabled
2. **gcloud CLI** installed and configured
3. **Docker** installed locally
4. **Terraform** (optional, for infrastructure as code)

## Step 1: Initial GCP Setup

### 1.1 Create GCP Project
```bash
# Set your project variables
export PROJECT_ID="supply-chain-agent-$(date +%s)"
export REGION="us-central1"
export SERVICE_NAME="supply-chain-agent"

# Create project
gcloud projects create $PROJECT_ID --name="Supply Chain Agent"

# Set as current project
gcloud config set project $PROJECT_ID

# Link billing account (replace BILLING_ACCOUNT_ID with yours)
gcloud beta billing projects link $PROJECT_ID --billing-account=BILLING_ACCOUNT_ID
```

### 1.2 Enable Required APIs
```bash
gcloud services enable \
    cloudbuild.googleapis.com \
    run.googleapis.com \
    sql-component.googleapis.com \
    sqladmin.googleapis.com \
    artifactregistry.googleapis.com \
    secretmanager.googleapis.com \
    monitoring.googleapis.com \
    logging.googleapis.com
```

### 1.3 Create Service Account
```bash
# Create service account for Cloud Run
gcloud iam service-accounts create supply-chain-sa \
    --description="Service account for Supply Chain Agent" \
    --display-name="Supply Chain Agent SA"

# Grant necessary roles
gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:supply-chain-sa@$PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/cloudsql.client"

gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:supply-chain-sa@$PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/secretmanager.secretAccessor"
```

## Step 2: Database Setup (Cloud SQL)

### 2.1 Create Cloud SQL Instance
```bash
# Create PostgreSQL instance
gcloud sql instances create supply-chain-db \
    --database-version=POSTGRES_15 \
    --tier=db-f1-micro \
    --region=$REGION \
    --storage-type=SSD \
    --storage-size=10GB \
    --backup-start-time=03:00

# Set root password
gcloud sql users set-password postgres \
    --instance=supply-chain-db \
    --password="$(openssl rand -base64 32)"

# Create application database
gcloud sql databases create supplychain \
    --instance=supply-chain-db
```

### 2.2 Store Database Credentials in Secret Manager
```bash
# Get instance connection name
export DB_CONNECTION_NAME=$(gcloud sql instances describe supply-chain-db --format="value(connectionName)")

# Store database URL in Secret Manager
gcloud secrets create DATABASE_URL --data-file=- <<EOF
postgresql://postgres:YOUR_PASSWORD@/$PROJECT_ID:$REGION:supply-chain-db/supplychain?host=/cloudsql/$DB_CONNECTION_NAME
EOF

# Store OpenAI API key (replace with your actual key)
echo "your-openai-api-key" | gcloud secrets create OPENAI_API_KEY --data-file=-
```

## Step 3: Container Registry Setup

### 3.1 Create Artifact Registry Repository
```bash
# Create repository for container images
gcloud artifacts repositories create supply-chain-repo \
    --repository-format=docker \
    --location=$REGION \
    --description="Supply Chain Agent container images"

# Configure Docker to use gcloud as credential helper
gcloud auth configure-docker $REGION-docker.pkg.dev
```

## Step 4: Build and Deploy Container

### 4.1 Update Application Configuration
Create production configuration files:

**Environment Variables for Cloud Run:**
- DATABASE_URL (from Secret Manager)
- OPENAI_API_KEY (from Secret Manager)
- ENVIRONMENT=production

### 4.2 Build and Push Container
```bash
# Build container image
docker build -t $REGION-docker.pkg.dev/$PROJECT_ID/supply-chain-repo/$SERVICE_NAME:latest .

# Push to Artifact Registry
docker push $REGION-docker.pkg.dev/$PROJECT_ID/supply-chain-repo/$SERVICE_NAME:latest
```

## Step 5: Deploy to Cloud Run

### 5.1 Deploy Service
```bash
gcloud run deploy $SERVICE_NAME \
    --image=$REGION-docker.pkg.dev/$PROJECT_ID/supply-chain-repo/$SERVICE_NAME:latest \
    --platform=managed \
    --region=$REGION \
    --service-account=supply-chain-sa@$PROJECT_ID.iam.gserviceaccount.com \
    --add-cloudsql-instances=$PROJECT_ID:$REGION:supply-chain-db \
    --set-secrets="DATABASE_URL=DATABASE_URL:latest,OPENAI_API_KEY=OPENAI_API_KEY:latest" \
    --allow-unauthenticated \
    --memory=2Gi \
    --cpu=2 \
    --timeout=300 \
    --max-instances=10 \
    --port=8000
```

### 5.2 Get Service URL
```bash
export SERVICE_URL=$(gcloud run services describe $SERVICE_NAME --region=$REGION --format="value(status.url)")
echo "Your Supply Chain Agent is deployed at: $SERVICE_URL"
```

## Step 6: CI/CD Pipeline (Cloud Build)

### 6.1 Create Cloud Build Configuration
See `cloudbuild.yaml` file for automated deployments.

### 6.2 Setup Build Triggers
```bash
# Connect your GitHub repository (interactive)
gcloud alpha builds triggers create github \
    --repo-name=supply-chain-agent \
    --repo-owner=YOUR_GITHUB_USERNAME \
    --branch-pattern="^main$" \
    --build-config=cloudbuild.yaml
```

## Step 7: Monitoring and Logging

### 7.1 Setup Custom Metrics
```bash
# Create custom metric for agent performance
gcloud logging metrics create agent_execution_time \
    --description="Time taken for agent execution" \
    --log-filter='resource.type="cloud_run_revision" AND jsonPayload.message="agent_execution_completed"'
```

### 7.2 Create Alerting Policy
```bash
# Create notification channel (replace with your email)
gcloud alpha monitoring channels create \
    --display-name="Admin Email" \
    --type=email \
    --channel-labels=email_address=YOUR_EMAIL@domain.com
```

## Step 8: Custom Domain (Optional)

### 8.1 Map Custom Domain
```bash
# Map domain to Cloud Run service
gcloud run domain-mappings create \
    --service=$SERVICE_NAME \
    --domain=api.yourdomain.com \
    --region=$REGION
```

## Step 9: Security Hardening

### 9.1 Enable Binary Authorization
```bash
# Create policy for container image verification
gcloud container binauthz policy import policy.yaml
```

### 9.2 Setup VPC Connector (for private Cloud SQL access)
```bash
# Create VPC connector for private networking
gcloud compute networks vpc-access connectors create supply-chain-connector \
    --region=$REGION \
    --subnet=default \
    --subnet-project=$PROJECT_ID \
    --min-instances=2 \
    --max-instances=3
```

## Testing Your Deployment

### 9.1 Health Check
```bash
curl "$SERVICE_URL/health"
```

### 9.2 Test Agent Endpoint
```bash
curl -X POST "$SERVICE_URL/run-agent" \
     -H "Content-Type: application/json" \
     -d '{"product_id": "TEST123"}'
```

## Cost Optimization

1. **Use Cloud Run's pay-per-use model**
2. **Set appropriate CPU and memory limits**
3. **Use Cloud SQL's automatic scaling**
4. **Set up budget alerts**

```bash
# Create budget alert
gcloud billing budgets create \
    --billing-account=YOUR_BILLING_ACCOUNT \
    --display-name="Supply Chain Agent Budget" \
    --budget-amount=100USD \
    --threshold-rule=percent:0.8,basis:CURRENT_SPEND
```

## Maintenance

### Regular Tasks:
1. **Monitor logs** via Cloud Logging
2. **Review performance** metrics
3. **Update container images** regularly
4. **Backup database** (automatic with Cloud SQL)
5. **Security patches** via container rebuilds

## Troubleshooting

### Common Issues:

1. **Service won't start**: Check logs with `gcloud run services logs read $SERVICE_NAME --region=$REGION`
2. **Database connection issues**: Verify Cloud SQL connector and credentials
3. **Memory issues**: Increase memory allocation in Cloud Run
4. **Cold starts**: Consider minimum instances setting

### Useful Commands:
```bash
# View service logs
gcloud run services logs read $SERVICE_NAME --region=$REGION --limit=50

# Update service
gcloud run services update $SERVICE_NAME --region=$REGION

# Scale service
gcloud run services update $SERVICE_NAME --region=$REGION --min-instances=1
```

## Next Steps

1. **Setup monitoring dashboards** in Cloud Console
2. **Configure backup strategies** for critical data
3. **Implement rate limiting** for API endpoints
4. **Add authentication** for production use
5. **Setup multi-region deployment** for high availability

---

This deployment provides a production-ready, scalable infrastructure for your Supply Chain AI Agent on Google Cloud Platform.