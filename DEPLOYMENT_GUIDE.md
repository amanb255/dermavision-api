# DermaVision Deployment Guide

## Backend Deployment (Render)

### 1. Create Render Account
- Go to https://render.com
- Sign up with GitHub

### 2. Create New Web Service
1. Click "New +" → "Web Service"
2. Connect your GitHub repository (or use "Public Git Repository" if not connected)
3. Repository URL: Your backend repo URL
4. Settings:
   - **Name**: `dermavision-api`
   - **Environment**: `Python 3`
   - **Region**: Choose closest to you
   - **Branch**: `main` or `master`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

### 3. Set Environment Variables on Render
In the "Environment" tab, add:

```
ENVIRONMENT=production
API_VERSION=1.0.0
ALLOWED_ORIGINS=https://your-app-name.vercel.app
```

**IMPORTANT**: Replace `your-app-name.vercel.app` with your actual Vercel domain (you'll get this after deploying frontend)

### 4. Deploy
- Click "Create Web Service"
- Wait for deployment (5-10 minutes)
- Your API will be live at: `https://dermavision-api.onrender.com`

### 5. Update CORS After Frontend Deployment
Once you have your Vercel URL, update the `ALLOWED_ORIGINS` environment variable to include it.

---

## Frontend Deployment (Vercel)

### 1. Create Vercel Account
- Go to https://vercel.com
- Sign up with GitHub

### 2. Update Environment Variables
Before deploying, update your frontend `.env` file:

**File**: `dermavision-frontend/.env`
```
VITE_API_BASE_URL=https://dermavision-api.onrender.com/api
VITE_APP_NAME=DermaVision
VITE_APP_VERSION=1.0.0
VITE_ENV=production
```

### 3. Create `.env.production` (Important!)
Create this file for production-specific settings:

**File**: `dermavision-frontend/.env.production`
```
VITE_API_BASE_URL=https://dermavision-api.onrender.com/api
VITE_ENV=production
```

### 4. Deploy to Vercel
1. Click "Add New..." → "Project"
2. Import your frontend repository
3. Settings will be auto-detected (Vite)
4. Add Environment Variables:
   - `VITE_API_BASE_URL` = `https://dermavision-api.onrender.com/api`
5. Click "Deploy"
6. Your site will be live at: `https://your-app-name.vercel.app`

### 5. Update Backend CORS
Go back to Render and update `ALLOWED_ORIGINS`:
```
ALLOWED_ORIGINS=https://your-app-name.vercel.app,https://www.your-app-name.vercel.app
```

---

## Post-Deployment Steps

### 1. Test Backend
```bash
curl https://dermavision-api.onrender.com/api/v1/health
```

Expected response:
```json
{
  "status": "healthy",
  "api_version": "1.0.0",
  "model": {"name": "DermaVision CNN", "version": "1.0"}
}
```

### 2. Test Frontend
- Visit your Vercel URL
- Login with: `demo@dermavision.com` / `demo123`
- Upload a test image
- Check browser console for any errors

---

## Important Notes

### Render Free Tier Limitations
- **Cold starts**: Service sleeps after 15 minutes of inactivity
- **First request**: Takes 30-60 seconds to wake up
- **Solution**: Keep service warm with a ping service (optional)

### Backend CORS Issues
If you get CORS errors:
1. Check Render environment variables
2. Make sure frontend URL is in `ALLOWED_ORIGINS`
3. Include both `https://app.vercel.app` and `https://www.app.vercel.app`

### Frontend API Connection
If frontend can't connect to backend:
1. Check `VITE_API_BASE_URL` in Vercel environment variables
2. Make sure it points to: `https://dermavision-api.onrender.com/api`
3. Redeploy frontend after changing env vars

---

## Custom Domain (Optional)

### For Frontend (Vercel)
1. Go to Project Settings → Domains
2. Add your custom domain
3. Update DNS records as instructed

### For Backend (Render)
1. Go to Service Settings → Custom Domains
2. Add your custom domain
3. Update DNS CNAME to point to Render

---

## Monitoring

### Backend Logs (Render)
- Dashboard → Your Service → Logs
- Check for errors or slow requests

### Frontend Logs (Vercel)
- Dashboard → Your Project → Deployments → Click deployment → View Logs

---

## Troubleshooting

### Issue: Backend returns 500 error
- Check Render logs
- Ensure model file (`best_model.h5`) is committed to repository
- Check all dependencies in `requirements.txt`

### Issue: Frontend shows "Network Error"
- Check browser console for exact error
- Verify `VITE_API_BASE_URL` is correct
- Test backend URL directly in browser

### Issue: CORS error
- Update `ALLOWED_ORIGINS` on Render to include your Vercel domain
- Include both with and without `www` subdomain
- Restart backend service after updating

---

## Quick Commands

### Redeploy Backend
```bash
# On Render: Manual Deploy → Clear build cache & deploy
```

### Redeploy Frontend
```bash
# Push to GitHub (if connected) or use Vercel CLI:
vercel --prod
```

---

## Cost Estimate
- **Backend (Render Free)**: $0/month (750 hours free)
- **Frontend (Vercel Free)**: $0/month (Unlimited for personal projects)
- **Total**: $0/month

---

## Support
- Render Docs: https://render.com/docs
- Vercel Docs: https://vercel.com/docs
- FastAPI Docs: https://fastapi.tiangolo.com
