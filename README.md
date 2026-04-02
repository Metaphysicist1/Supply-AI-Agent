# Supply Chain Agent - GCP Deployment

A comprehensive AI-powered supply chain management agent deployed on Google Cloud Platform with FastAPI, LangGraph, and PostgreSQL.

## 🚀 Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Frontend UI   │───▶│   Cloud Run      │───▶│   Cloud SQL     │
│   (HTML/JS)     │    │   (FastAPI)      │    │   (PostgreSQL)  │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                              │                         │
                              ▼                         │
                       ┌──────────────────┐              │
                       │   LangGraph      │              │
                       │   AI Agent       │              │
                       └──────────────────┘              │
                              │                         │
                              ▼                         │
                       ┌──────────────────┐              │
                       │   OpenAI API     │              │
                       │   (GPT-4)        │              │
                       └──────────────────┘              │
                                                        │
┌─────────────────────────────────────────────────────────┘
│
├── Artifact Registry (Container Images)
├── Secret Manager (API Keys, DB Credentials)
├── Cloud Monitoring & Logging
├── Cloud Build (CI/CD)
└── IAM (Security & Access Control)
```

## 🛠️ Components

- **Frontend**: Responsive HTML/JavaScript interface
- **Backend**: FastAPI with async support
- **AI Agent**: LangGraph with OpenAI GPT-4
- **Database**: Cloud SQL PostgreSQL
- **Infrastructure**: Terraform for IaC
- **Monitoring**: Cloud Monitoring with custom dashboards
- **Security**: IAM, Secret Manager, VPC networking

## 📋 Prerequisites

### Local Development
- Python 3.11+
- Docker & Docker Compose
- Git

### GCP Deployment
- Google Cloud Account with billing enabled
- gcloud CLI installed and configured
- Terraform (optional, for IaC)
- OpenAI API key

## 🚀 Quick Start

### 1. Local Development Setup

```bash
# Clone the repository
git clone <repository-url>
cd supply-chain-agent

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env with your configuration

# Run the application
uvicorn app.main:app --reload --port 8000
```

### 2. GCP Deployment (Automated)

#### Option A: Using Deployment Script
```bash
# Set your GCP project ID
export PROJECT_ID="your-gcp-project-id"

# Run automated deployment
./scripts/deploy.sh
```

#### Option B: Using Terraform
```bash
# Configure Terraform variables
cd infra/terraform
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars with your values

# Deploy infrastructure
./scripts/terraform-deploy.sh
```

### 3. Manual GCP Setup

If you prefer to deploy step by step, follow the [detailed deployment guide](docs/GCP_DEPLOYMENT_GUIDE.md).

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `DATABASE_URL` | PostgreSQL connection string | Yes |
| `OPENAI_API_KEY` | OpenAI API key for GPT-4 | Yes |
| `ENVIRONMENT` | Environment (development/production) | No |
| `LOG_LEVEL` | Logging level (INFO/DEBUG/ERROR) | No |

### Database Configuration

The application uses PostgreSQL for storing:
- Agent execution history
- Product inventory data
- System configuration
- Performance metrics

### Secret Management

Sensitive data is stored in Google Cloud Secret Manager:
- Database credentials
- API keys
- Configuration values

## 📖 API Documentation

Once deployed, access the interactive API documentation:
- Swagger UI: `https://your-service-url/docs`
- ReDoc: `https://your-service-url/redoc`

### Key Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check and system status |
| `/run-agent` | POST | Execute supply chain agent |
| `/executions/{product_id}` | GET | Get execution history |
| `/inventory/{product_id}` | GET | Get inventory status |
| `/metrics` | GET | System metrics |

### Example Agent Request

```bash
curl -X POST "https://your-service-url/run-agent" \
     -H "Content-Type: application/json" \
     -d '{
       "product_id": "SKU123456",
       "analysis_type": "full"
     }'
```

## 📊 Monitoring & Observability

### Cloud Monitoring Setup

```bash
# Setup monitoring dashboards and alerts
./scripts/setup-monitoring.sh
```

### Key Metrics
- Request rate and response times
- Error rates and types
- Database connection health
- Memory and CPU utilization
- Agent execution times

### Logging
Structured logging with:
- Request/response tracking
- Agent execution flows
- Error details and stack traces
- Performance metrics

## 🔒 Security

### Authentication & Authorization
- Service Account-based authentication
- IAM roles and permissions
- VPC networking for database access
- HTTPS/TLS encryption

### Security Best Practices
- Secrets stored in Secret Manager
- Container scanning enabled
- Network isolation with VPC
- Regular security updates

## 🚀 CI/CD Pipeline

### Cloud Build Configuration

The repository includes automated CI/CD with Cloud Build:

1. **Trigger**: Push to `main` branch
2. **Build**: Docker container creation
3. **Test**: Automated testing suite
4. **Deploy**: Cloud Run deployment
5. **Notify**: Success/failure notifications

### Manual Pipeline Setup

```bash
# Connect GitHub repository
gcloud builds triggers create github \
    --repo-name=supply-chain-agent \
    --repo-owner=YOUR_GITHUB_USERNAME \
    --branch-pattern="^main$" \
    --build-config=cloudbuild.yaml
```

## 🧪 Testing

### Local Testing
```bash
# Run unit tests
python -m pytest tests/unit/

# Run integration tests
python -m pytest tests/integration/

# Run with coverage
python -m pytest --cov=app tests/
```

### Load Testing
```bash
# Install locust
pip install locust

# Run load tests
locust -f tests/load/locustfile.py --host=https://your-service-url
```

## 📝 Development

### Project Structure
```
supply-chain-agent/
├── app/
│   ├── main.py                 # FastAPI application
│   ├── database/               # Database models and connections
│   ├── graph/                  # LangGraph agent components
│   ├── nodes/                  # Agent node implementations
│   ├── schemas/                # Pydantic models
│   └── utils/                  # Utilities and helpers
├── frontend/
│   └── index.html             # Web interface
├── infra/
│   └── terraform/             # Infrastructure as Code
├── tests/
│   ├── unit/                  # Unit tests
│   └── integration/           # Integration tests
├── scripts/                   # Deployment and utility scripts
├── monitoring/                # Monitoring configurations
└── docs/                      # Documentation
```

### Adding New Agent Nodes

1. Create node in `app/nodes/`
2. Add to graph in `app/graph/builder.py`
3. Update state model in `app/graph/state.py`
4. Add tests in `tests/`

### Database Migrations

```bash
# Create migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head
```

## 🛠️ Troubleshooting

### Common Issues

#### Service Won't Start
```bash
# Check logs
gcloud run services logs read supply-chain-agent --region=us-central1

# Check service status
gcloud run services describe supply-chain-agent --region=us-central1
```

#### Database Connection Issues
```bash
# Test Cloud SQL connectivity
gcloud sql connect supply-chain-db --user=postgres

# Check proxy connection
cloud_sql_proxy -instances=PROJECT:REGION:INSTANCE=tcp:5432
```

#### Memory/Performance Issues
```bash
# Increase memory allocation
gcloud run services update supply-chain-agent \
    --memory=4Gi \
    --region=us-central1
```

### Debug Mode

Set `LOG_LEVEL=DEBUG` for detailed logging:
```bash
gcloud run services update supply-chain-agent \
    --set-env-vars=LOG_LEVEL=DEBUG \
    --region=us-central1
```

## 📚 Additional Resources

- [GCP Deployment Guide](docs/GCP_DEPLOYMENT_GUIDE.md)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Cloud Run Documentation](https://cloud.google.com/run/docs)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues and questions:
1. Check the [troubleshooting guide](#troubleshooting)
2. Review [GitHub issues](https://github.com/your-repo/issues)
3. Create a new issue with detailed information

---

**Happy coding! 🚀**# Supply-AI-Agent
