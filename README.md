# OCR Cloud Run API

Production-ready serverless OCR API built with FastAPI and Google Cloud Vision, designed for Google Cloud Run deployment.

## 🎯 Features

- **Fast & Scalable**: Serverless architecture on Cloud Run
- **Accurate OCR**: Google Cloud Vision API for text extraction
- **Secure**: File validation, size limits, and type checking
- **Stateless**: Memory-only processing, no disk writes
- **Production-Ready**: Comprehensive error handling and logging
- **Cost-Effective**: Pay-per-use pricing with generous free tier

## 📋 API Specification

### Endpoint: `POST /extract-text`

Extract text from uploaded images.

**Request:**
- Method: `POST`
- Content-Type: `multipart/form-data`
- Field name: `image`
- Supported formats: JPG, JPEG, PNG, GIF
- Max file size: 10MB

**Response (Success - 200):**
```json
{
  "success": true,
  "text": "extracted text content",
  "confidence": 0.95,
  "processing_time_ms": 1234
}
```

**Response (Error):**
```json
{
  "success": false,
  "error": "error description",
  "status_code": 413
}
```

**Status Codes:**
- `200` - Success
- `413` - File size exceeded (>10MB)
- `415` - Unsupported file type
- `422` - Missing or invalid request
- `500` - Internal server error
- `503` - OCR service unavailable

### Health Check: `GET /health`

Returns service health status.

**Response:**
```json
{
  "status": "healthy",
  "service": "ocr-api"
}
```

## 🚀 Local Development

### Prerequisites

- Python 3.11+
- Google Cloud account with Vision API enabled
- GCP service account key (for local testing)

### Setup

1. **Clone and navigate to project:**
```bash
cd ocr-cloud-run
```

2. **Create virtual environment:**
```bash
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Set up GCP credentials:**
```bash
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/your/service-account-key.json"
```

5. **Run the application:**
```bash
python -m app.main
```

The API will be available at `http://localhost:8080`

### Test the API

```bash
# Test health endpoint
curl http://localhost:8080/health

# Test OCR extraction
curl -X POST \
  -F "image=@sample_images/test_image.jpg" \
  http://localhost:8080/extract-text
```

## 🐳 Docker Deployment

### Build Image

```bash
docker build -t ocr-api .
```

### Run Container

```bash
docker run -p 8080:8080 \
  -e GOOGLE_APPLICATION_CREDENTIALS=/secrets/gcp-key.json \
  -v /path/to/your/service-account-key.json:/secrets/gcp-key.json:ro \
  ocr-api
```

## ☁️ Google Cloud Run Deployment

### Prerequisites

1. **Enable required APIs:**
```bash
gcloud services enable run.googleapis.com
gcloud services enable vision.googleapis.com
gcloud services enable cloudbuild.googleapis.com
```

2. **Set project and region:**
```bash
export PROJECT_ID="your-gcp-project-id"
export REGION="us-central1"
gcloud config set project $PROJECT_ID
```

### Deploy to Cloud Run

**Option 1: Deploy from source (recommended)**
```bash
gcloud run deploy ocr-api \
  --source . \
  --platform managed \
  --region $REGION \
  --allow-unauthenticated \
  --memory 512Mi \
  --cpu 1 \
  --max-instances 10 \
  --timeout 60s
```

**Option 2: Deploy from Docker image**
```bash
# Build and push to Container Registry
gcloud builds submit --tag gcr.io/$PROJECT_ID/ocr-api

# Deploy
gcloud run deploy ocr-api \
  --image gcr.io/$PROJECT_ID/ocr-api \
  --platform managed \
  --region $REGION \
  --allow-unauthenticated \
  --memory 512Mi \
  --cpu 1 \
  --max-instances 10 \
  --timeout 60s
```

### Service Account Permissions

The Cloud Run service needs Vision API access:

```bash
# Get the service account email
SERVICE_ACCOUNT=$(gcloud run services describe ocr-api \
  --region $REGION \
  --format 'value(spec.template.spec.serviceAccountName)')

# Grant Service Usage Consumer role (required to call Google Cloud APIs)
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:$SERVICE_ACCOUNT" \
  --role="roles/serviceusage.serviceUsageConsumer"
```

### Test Deployed Service

```bash
# Get service URL
SERVICE_URL=$(gcloud run services describe ocr-api \
  --region $REGION \
  --format 'value(status.url)')

# Test the API
curl -X POST \
  -F "image=@sample_images/test_image.jpg" \
  $SERVICE_URL/extract-text
```

## 💰 Cost & Quota Information

### Google Cloud Vision API Pricing

- **Free tier**: 1,000 units/month
- **After free tier**: $1.50 per 1,000 units
- **1 unit** = 1 image processed

### Cloud Run Pricing

- **Free tier**: 2 million requests/month
- **Compute**: $0.00002400 per vCPU-second
- **Memory**: $0.00000250 per GiB-second
- **Requests**: $0.40 per million requests

**Estimated cost for 10,000 requests/month**: ~$0.50-$2.00

### Set Up Billing Alerts

```bash
# Create budget alert
gcloud billing budgets create \
  --billing-account=BILLING_ACCOUNT_ID \
  --display-name="OCR API Budget" \
  --budget-amount=10USD \
  --threshold-rule=percent=50 \
  --threshold-rule=percent=90
```

## 🔧 Configuration

### Environment Variables

- `PORT`: Server port (default: 8080)
- `GOOGLE_APPLICATION_CREDENTIALS`: Path to GCP service account key (local only)

### Adjustable Limits

Edit `app/validators.py` to modify:
- `MAX_FILE_SIZE`: Maximum upload size (default: 10MB)
- `ALLOWED_MIME_TYPES`: Supported image formats

## 📊 Monitoring & Logging

View logs in Cloud Run:
```bash
gcloud run services logs read ocr-api --region $REGION --limit 50
```

Or use Cloud Console:
- Navigate to Cloud Run → ocr-api → Logs

## 🐛 Troubleshooting

### Common Issues

**1. "Vision API not enabled"**
```bash
gcloud services enable vision.googleapis.com
```

**2. "Permission denied" errors**
- Ensure service account has `roles/cloudvision.user` role
- Check `GOOGLE_APPLICATION_CREDENTIALS` is set correctly

**3. "File size exceeded" (local testing)**
- Verify image is under 10MB
- Check Docker has sufficient memory allocated

**4. Low confidence scores**
- Ensure image has good contrast and resolution
- Try preprocessing images for better OCR results

### Debug Mode

Run locally with debug logging:
```bash
LOG_LEVEL=DEBUG python -m app.main
```

## 📁 Project Structure

```
ocr-cloud-run/
├── app/
│   ├── main.py          # FastAPI application
│   ├── ocr.py           # Google Cloud Vision integration
│   └── validators.py    # File validation logic
├── sample_images/
│   └── test_image.jpg   # Sample test image
├── requirements.txt     # Python dependencies
├── Dockerfile          # Container configuration
└── README.md           # This file
```

## 🔐 Security Best Practices

1. **Never commit service account keys** to version control
2. **Use IAM roles** instead of keys in production
3. **Enable authentication** for production deployments:
   ```bash
   gcloud run deploy ocr-api --no-allow-unauthenticated
   ```
4. **Set up VPC** for private deployments
5. **Configure CORS** appropriately in `app/main.py`

## 📚 Additional Resources

- [Google Cloud Vision API Documentation](https://cloud.google.com/vision/docs)
- [Cloud Run Documentation](https://cloud.google.com/run/docs)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

## 📝 License

This project is provided as-is for demonstration purposes.

---

**Built with ❤️ using FastAPI and Google Cloud Platform**
