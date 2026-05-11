# DermaVision API - Deployment Guide

This guide covers deploying the DermaVision API to Render, a cloud platform that offers free tier hosting for web services.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Deployment to Render](#deployment-to-render)
- [Environment Configuration](#environment-configuration)
- [Post-Deployment Testing](#post-deployment-testing)
- [Free Tier Limitations](#free-tier-limitations)
- [Troubleshooting](#troubleshooting)
- [Monitoring and Logs](#monitoring-and-logs)
- [Alternative Deployment Options](#alternative-deployment-options)

## Prerequisites

Before deploying, ensure you have:

1. **GitHub Account**: Code must be hosted on GitHub (or GitLab/Bitbucket)
2. **Render Account**: Sign up at https://render.com (free tier available)
3. **Working Application**: Test locally to ensure everything works
4. **Model File**: Ensure `ml_model/best_model.h5` is included in your repository (if size permits) or configure external storage
5. **Git Repository**: All code committed and pushed to remote repository

### Important Files Checklist

Verify these files exist in your repository:

- [x] `requirements.txt` - Python dependencies
- [x] `Procfile` - Render deployment configuration
- [x] `.gitignore` - Excludes sensitive files and large artifacts
- [x] `app/main.py` - FastAPI application entry point
- [x] `ml_model/best_model.h5` - Trained model file (~6MB)

## Deployment to Render

### Step 1: Create New Web Service

1. Log in to your Render dashboard at https://dashboard.render.com
2. Click **"New +"** button in the top right
3. Select **"Web Service"** from the dropdown menu
4. Connect your GitHub account if not already connected
5. Select your `dermavision-api` repository

### Step 2: Configure Web Service

Fill in the following configuration:

#### Basic Settings

| Field | Value | Description |
|-------|-------|-------------|
| **Name** | `dermavision-api` | Unique service name |
| **Region** | Select nearest to users | e.g., Oregon (US West) |
| **Branch** | `main` or `master` | Git branch to deploy |
| **Root Directory** | (leave blank) | Deploy from repository root |
| **Runtime** | `Python 3` | Auto-detected |

#### Build & Deploy Settings

| Field | Value |
|-------|-------|
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |

**Note**: The `$PORT` environment variable is automatically set by Render.

#### Instance Type

- **Free Tier**: Select "Free" ($0/month)
  - 512 MB RAM
  - Shared CPU
  - Sleeps after 15 minutes of inactivity
  - 750 hours/month free

- **Starter Tier**: $7/month
  - 512 MB RAM
  - Doesn't sleep
  - Better for production

### Step 3: Environment Variables

Click **"Advanced"** to add environment variables:

| Key | Value | Description |
|-----|-------|-------------|
| `ENVIRONMENT` | `production` | Application environment |
| `ALLOWED_ORIGINS` | `https://yourdomain.com,https://dermavision-frontend.onrender.com` | Frontend URL(s) - comma-separated |
| `API_VERSION` | `1.0.0` | API version |

**Important**: Replace `https://yourdomain.com` with your actual frontend URL. After deployment, update this with your Render service URL.

#### Adding Environment Variables

1. Click **"Add Environment Variable"**
2. Enter Key and Value
3. Repeat for each variable
4. Click **"Create Web Service"**

### Step 4: Deploy

1. Click **"Create Web Service"** button at the bottom
2. Render will start building your application
3. Monitor build logs in real-time
4. Wait for "Live" status (typically 5-10 minutes first time)

### Step 5: Verify Deployment

Once deployed, you'll receive a URL like: `https://dermavision-api.onrender.com`

Test the deployment:

```bash
# Test health endpoint
curl https://dermavision-api.onrender.com/api/v1/health

# Expected response:
{
  "status": "healthy",
  "timestamp": "2026-05-07T10:30:00",
  "api_version": "1.0.0",
  "model": {
    "name": "DermaVision CNN",
    "version": "1.0"
  }
}
```

## Environment Configuration

### Production Environment Variables

For production deployment, configure these variables:

```env
# Required
ENVIRONMENT=production
ALLOWED_ORIGINS=https://your-frontend-domain.com
API_VERSION=1.0.0

# Optional (auto-set by Render)
PORT=10000
```

### CORS Configuration

Update `ALLOWED_ORIGINS` to include:
- Your production frontend domain
- Development/staging environments if needed
- Multiple origins separated by commas (no spaces)

Example:
```
ALLOWED_ORIGINS=https://dermavision.com,https://staging.dermavision.com,https://dermavision-frontend.onrender.com
```

### Updating Environment Variables

1. Go to your Render dashboard
2. Select your web service
3. Navigate to **"Environment"** tab
4. Click **"Add Environment Variable"** or edit existing ones
5. Click **"Save Changes"**
6. Service will automatically redeploy with new variables

## Post-Deployment Testing

### Testing Checklist

After deployment, verify all endpoints:

#### 1. Health Check
```bash
curl https://your-app.onrender.com/api/v1/health
```
Expected: 200 OK with health status

#### 2. API Documentation
Visit in browser:
- Swagger UI: `https://your-app.onrender.com/docs`
- ReDoc: `https://your-app.onrender.com/redoc`

#### 3. Prediction Endpoint
```bash
curl -X POST https://your-app.onrender.com/api/v1/predict \
  -F "file=@test_image.jpg"
```
Expected: 200 OK with prediction data

#### 4. Report Generation
```bash
curl -X POST https://your-app.onrender.com/api/v1/generate-report \
  -H "Content-Type: application/json" \
  -d @sample_report_request.json \
  --output report.pdf
```
Expected: PDF file downloaded

#### 5. Error Handling
```bash
# Test invalid file type
curl -X POST https://your-app.onrender.com/api/v1/predict \
  -F "file=@document.txt"
```
Expected: 400 Bad Request with error message

#### 6. CORS Headers
```bash
curl -I -X OPTIONS https://your-app.onrender.com/api/v1/health \
  -H "Origin: https://your-frontend.com"
```
Expected: CORS headers present

### Performance Testing

Monitor response times:
```bash
# Test cold start time (after service sleeps on free tier)
time curl https://your-app.onrender.com/api/v1/health

# Test warm response time
time curl https://your-app.onrender.com/api/v1/health
```

## Free Tier Limitations

### Render Free Tier Constraints

1. **Sleep After Inactivity**
   - Service sleeps after 15 minutes of no requests
   - Cold start takes 30-60 seconds to wake up
   - Solution: Use cron job or uptime monitor to keep alive

2. **Resource Limits**
   - 512 MB RAM (sufficient for this application)
   - Shared CPU resources
   - May experience slower performance under load

3. **Monthly Hours**
   - 750 free hours per month
   - Enough for one service running continuously

4. **Build Time**
   - Limited build minutes
   - TensorFlow installation takes 2-4 minutes

5. **No Custom Domains on Free**
   - Custom domains require paid plan
   - Use `your-app.onrender.com` subdomain

### Optimizations for Free Tier

#### 1. Keep Service Awake
Use a free uptime monitoring service:

- **UptimeRobot**: https://uptimerobot.com (free tier available)
  - Monitor health endpoint every 5 minutes
  - Prevents service from sleeping

- **Cron-job.org**: https://cron-job.org
  - Schedule HTTP requests to keep alive

#### 2. Optimize Dependencies
```bash
# Use smaller TensorFlow build if available
tensorflow-cpu==2.15.0  # Instead of full tensorflow
```

#### 3. Reduce Build Time
Add `.buildpacks` file if needed for faster builds.

### When to Upgrade

Consider upgrading to Starter ($7/month) or higher tier if:
- Cold starts are unacceptable for your use case
- Need consistent performance
- Require custom domain
- Need more than 512MB RAM
- Have high traffic volume

## Troubleshooting

### Common Issues and Solutions

#### 1. Build Fails - Dependency Installation

**Error**: `ERROR: Could not find a version that satisfies the requirement tensorflow==2.15.0`

**Solution**:
- Check Python version compatibility
- Update `requirements.txt` with compatible versions
- Verify all dependencies are available on PyPI

```bash
# Test locally first
pip install -r requirements.txt
```

#### 2. Application Won't Start

**Error**: `Application failed to start`

**Solution**:
- Check start command syntax in Procfile
- Verify `app.main:app` path is correct
- Review logs for detailed error messages
- Ensure all required files are in repository

```bash
# Test start command locally
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

#### 3. Model File Not Found

**Error**: `FileNotFoundError: [Errno 2] No such file or directory: 'ml_model/best_model.h5'`

**Solution**:
- Verify model file is committed to repository
- Check file size (GitHub has 100MB limit per file)
- Consider using Git LFS for large files
- Alternatively, load model from external storage (AWS S3, etc.)

#### 4. Out of Memory (OOM)

**Error**: `Killed` or `Out of memory`

**Solution**:
- Optimize model loading (lazy loading)
- Reduce image processing memory usage
- Upgrade to paid tier with more RAM
- Implement model caching efficiently

```python
# Lazy load model only when needed
class ModelService:
    _model = None
    
    @property
    def model(self):
        if self._model is None:
            self._model = load_model('ml_model/best_model.h5')
        return self._model
```

#### 5. CORS Errors

**Error**: `Access to fetch at '...' has been blocked by CORS policy`

**Solution**:
- Update `ALLOWED_ORIGINS` environment variable
- Include frontend domain(s)
- Ensure no trailing slashes in URLs
- Check CORS middleware configuration

```env
ALLOWED_ORIGINS=https://frontend.com,http://localhost:5173
```

#### 6. Cold Start Timeout

**Error**: Service takes too long to respond after sleeping

**Solution**:
- Implement health check endpoint optimization
- Use uptime monitor to prevent sleeping
- Upgrade to paid tier for always-on service
- Optimize application startup time

#### 7. SSL/HTTPS Issues

**Error**: Certificate or HTTPS connection problems

**Solution**:
- Render provides automatic HTTPS
- Ensure frontend uses `https://` not `http://`
- Check that custom domain SSL is configured

## Monitoring and Logs

### Viewing Logs

#### Real-time Logs
1. Go to Render dashboard
2. Select your service
3. Click **"Logs"** tab
4. View real-time streaming logs

#### Download Logs
```bash
# Using Render CLI (if installed)
render logs dermavision-api --tail 100
```

### Log Levels

The application logs different levels:

- **INFO**: Normal operations, requests
- **WARNING**: Non-critical issues
- **ERROR**: Request failures, exceptions
- **DEBUG**: Detailed debugging info (development only)

### Key Metrics to Monitor

1. **Response Times**
   - Health check: < 500ms (warm)
   - Predictions: < 3 seconds
   - Report generation: < 5 seconds

2. **Error Rates**
   - 4xx errors: Client errors (bad requests)
   - 5xx errors: Server errors (should be < 1%)

3. **Memory Usage**
   - Should stay under 400MB on free tier
   - Monitor for memory leaks

4. **Cold Start Performance**
   - Initial load: 30-60 seconds (free tier)
   - Model loading: 5-10 seconds

### Setting Up Monitoring

#### 1. UptimeRobot Setup
1. Sign up at https://uptimerobot.com
2. Add new monitor:
   - Type: HTTP(s)
   - URL: `https://your-app.onrender.com/api/v1/health`
   - Interval: 5 minutes
3. Configure alerts (email/SMS)

#### 2. Application Performance Monitoring (APM)

For production, consider integrating:
- **Sentry**: Error tracking and performance monitoring
- **New Relic**: Full APM solution (free tier available)
- **DataDog**: Infrastructure and application monitoring

Example Sentry integration:
```bash
pip install sentry-sdk[fastapi]
```

```python
# Add to app/main.py
import sentry_sdk
sentry_sdk.init(dsn="your-sentry-dsn")
```

### Health Check Monitoring

Create a monitoring dashboard:

```bash
# Simple monitoring script
#!/bin/bash
while true; do
  STATUS=$(curl -s -o /dev/null -w "%{http_code}" https://your-app.onrender.com/api/v1/health)
  echo "$(date): Status $STATUS"
  sleep 300  # Check every 5 minutes
done
```

## Alternative Deployment Options

### Other Cloud Platforms

#### 1. Heroku
- Similar to Render
- Free tier available (with limitations)
- Easy deployment with Git

#### 2. Railway
- Modern platform with free tier
- Auto-scaling
- Easy environment management

#### 3. Google Cloud Run
- Pay-per-use pricing
- Automatic scaling to zero
- Container-based deployment

#### 4. AWS Elastic Beanstalk
- Comprehensive AWS integration
- More configuration required
- Free tier available (12 months)

#### 5. DigitalOcean App Platform
- Simple deployment
- Starting at $5/month
- Better performance than free tiers

### Docker Deployment

For containerized deployment:

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t dermavision-api .
docker run -p 8000:8000 dermavision-api
```

### VPS Deployment

For self-hosted deployment on VPS (DigitalOcean, Linode, etc.):

```bash
# Install dependencies
sudo apt update
sudo apt install python3.11 python3-pip nginx

# Clone and setup
git clone <repo-url>
cd dermavision-api
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run with Gunicorn
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

---

## Support and Resources

- **Render Documentation**: https://render.com/docs
- **FastAPI Documentation**: https://fastapi.tiangolo.com
- **TensorFlow Documentation**: https://www.tensorflow.org

For issues specific to this application, please check the main [README.md](README.md) or open an issue in the project repository.

---

**Last Updated**: May 2026
