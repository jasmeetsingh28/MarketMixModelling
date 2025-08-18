#!/bin/bash
# Google Cloud Run deployment script

set -e

echo "🚀 Preparing for Google Cloud Run deployment..."

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo "❌ Google Cloud SDK is not installed. Please install it first."
    exit 1
fi

# Set project variables
PROJECT_ID=${1:-"uae-lev-mmm-acc"}
SERVICE_NAME=${2:-"marketing-analytics-backend"}
REGION=${3:-"asia-south1"}

echo "📋 Deployment Configuration:"
echo "  Project ID: $PROJECT_ID"
echo "  Service Name: $SERVICE_NAME" 
echo "  Region: $REGION"

# Ensure we have the minimal requirements for source-based deployment
echo "📦 Using requirements-minimal.txt for source deployment..."
if [ ! -f "requirements.txt" ]; then
    cp requirements-minimal.txt requirements.txt
    echo "✅ Created requirements.txt from minimal template"
fi

echo "🏗️ Deploying source code to Google Cloud Run with Python 3.11..."

# Deploy to Cloud Run using source-based deployment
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
    --port 8080 \
    --command "python" \
    --args "main.py"

echo "✅ Deployment complete!"
echo "🌐 Service URL: https://$SERVICE_NAME-$PROJECT_ID.a.run.app"
echo "📋 Note: Using source-based deployment with Python 3.11 runtime"

echo "🧹 Cleanup complete."
