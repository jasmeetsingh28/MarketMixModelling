# Cloud Deployment Guide

This guide explains how to deploy the Marketing Analytics application to Google Cloud Run without PostgreSQL dependencies.

## 🎯 Problem Solved

The original deployment error occurred because:
1. `psycopg2-binary` was trying to compile from source
2. PostgreSQL client libraries were not available in the cloud environment
3. The application required a database connection even when using CSV data

## ✅ Solutions Implemented

### 1. Optional PostgreSQL Dependencies
- Made `psycopg2` import optional in `db_processor.py`
- Added `CLOUD_MODE` environment variable to force CSV-only mode
- Created fallback path resolution for CSV files

### 2. Cloud-Optimized Requirements
- `requirements-minimal.txt`: No PostgreSQL dependencies
- `requirements-cloud.txt`: Includes psycopg2-binary with proper versioning
- Original `requirements.txt`: For local development

### 3. Deployment Configurations
- `Dockerfile`: Multi-stage build optimized for Cloud Run
- `app.yaml`: Google App Engine configuration
- `deploy-cloud.sh`: Automated deployment script

## 🚀 Quick Deployment

### Option 1: Using the Deployment Script (Recommended)
```bash
# Make script executable
chmod +x deploy-cloud.sh

# Deploy to Google Cloud Run (deploys directly from source code)
./deploy-cloud.sh your-project-id uae-lev-mmm us-central1
```

### Option 2: Manual Source-Based Deployment
```bash
# Set environment variables
export PROJECT_ID="your-project-id"
export SERVICE_NAME="uae-lev-mmm"
export REGION="us-central1"

# Deploy using gcloud with source-based deployment
gcloud run deploy $SERVICE_NAME \
    --source . \
    --project $PROJECT_ID \
    --region $REGION \
    --platform managed \
    --allow-unauthenticated \
    --set-env-vars CLOUD_MODE=true \
    --memory 4Gi \
    --cpu 2 \
    --max-instances 10 \
    --timeout 300 \
    --port 8080
```

### Option 3: Deploy from GitHub Repository
```bash
# Deploy directly from GitHub repository
gcloud run deploy uae-lev-mmm \
    --source https://github.com/levent-analytics/marketing-analytics \
    --project your-project-id \
    --region us-central1 \
    --platform managed \
    --allow-unauthenticated \
    --set-env-vars CLOUD_MODE=true \
    --memory 4Gi \
    --cpu 2
```

## 🔧 Environment Variables

### Required for Cloud Deployment
- `CLOUD_MODE=true` - Forces CSV-only mode, disables PostgreSQL

### Optional Database Configuration (for hybrid deployments)
- `DB_HOST` - Database host (default: localhost)
- `DB_NAME` - Database name (default: marketing_analytics)
- `DB_USER` - Database user (default: current system user)
- `DB_PORT` - Database port (default: 5432)

## 📁 File Structure for Cloud

The application automatically handles different deployment modes:

```
/app/
├── backend/
│   ├── server.py          # Main FastAPI application
│   ├── db_processor.py    # Data processor with CSV fallback
│   └── requirements.txt   # Full dependencies (with PostgreSQL)
├── modelling/
│   └── models/
│       ├── SRD_FINAL.csv  # Fallback data source
│       └── meridian_model.py
├── requirements-minimal.txt   # No PostgreSQL deps
├── requirements-cloud.txt     # Cloud-optimized deps
└── Dockerfile                 # Multi-stage build
```

## 🎛️ Configuration Modes

### Local Development (Full Features)
- Uses PostgreSQL database if available
- Falls back to CSV if database unavailable
- Full Meridian MMM training capability

### Cloud Deployment (CSV-Only)
- `CLOUD_MODE=true` forces CSV-only mode
- No PostgreSQL dependencies required
- Uses pre-trained models or lightweight training

## 🩺 Health Checks

The application includes built-in health checks:

```bash
# Check if service is running
curl https://your-service-url/api/health

# Expected response
{"status":"healthy","model_ready":true}
```

## 🐛 Troubleshooting

### PostgreSQL Build Errors
If you still get psycopg2 build errors:
1. Use `requirements-minimal.txt` instead
2. Ensure `CLOUD_MODE=true` is set
3. Remove psycopg2 from requirements entirely

### CSV File Not Found
- Ensure `modelling/models/SRD_FINAL.csv` exists
- Check file permissions and path resolution
- Verify Docker build includes CSV file

### Memory Issues
- Increase Cloud Run memory allocation to 2-4GB
- Reduce TensorFlow/Meridian model complexity
- Consider using pre-trained models

## 📊 Performance Considerations

### Resource Requirements
- **CPU**: 2 vCPUs recommended for Meridian models
- **Memory**: 2-4GB depending on data size
- **Timeout**: 300 seconds for model training operations

### Cost Optimization
- Use `min_instances: 0` for development
- Set `max_instances: 10` to control costs
- Consider using pre-trained models to reduce startup time

## 🔐 Security

- Application runs as non-root user
- No sensitive data in environment variables
- HTTPS enforced by Cloud Run
- CORS configured for frontend access

## 📈 Monitoring

Cloud Run provides built-in monitoring:
- Request latency and volume
- Error rates and status codes
- Memory and CPU utilization
- Application logs via Cloud Logging
