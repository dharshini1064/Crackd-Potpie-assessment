# Deployment Guide 🚀

This guide covers deploying MockMentor to production using popular platforms.

## Prerequisites

- GitHub account
- Vercel account (for frontend)
- Railway/Render account (for backend)
- OpenRouter API key

## Frontend Deployment (Vercel)

### Option 1: Vercel Dashboard (Recommended)

1. **Push your code to GitHub**
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/yourusername/mockmentor.git
git push -u origin main
```

2. **Import to Vercel**
   - Go to [vercel.com](https://vercel.com)
   - Click "New Project"
   - Import your GitHub repository
   - Configure project:
     - Framework Preset: Next.js
     - Root Directory: ./
     - Build Command: `npm run build`
     - Output Directory: `.next`

3. **Set Environment Variables**
   - `NEXT_PUBLIC_API_URL`: Your backend URL (e.g., `https://your-backend.railway.app`)
   - `NODE_ENV`: `production`

4. **Deploy**
   - Click "Deploy"
   - Wait for build to complete
   - Your app will be live at `https://your-project.vercel.app`

### Option 2: Vercel CLI

```bash
npm install -g vercel
vercel login
vercel --prod
```

## Backend Deployment (Railway)

### Step-by-Step

1. **Prepare backend for deployment**

Create `backend/Procfile`:
```
web: uvicorn main_simple:app --host 0.0.0.0 --port $PORT
```

Create `backend/runtime.txt`:
```
python-3.10.0
```

2. **Deploy to Railway**
   - Go to [railway.app](https://railway.app)
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Choose your repository
   - Set root directory to `backend`

3. **Set Environment Variables**
   - `OPENROUTER_API_KEY`: Your OpenRouter API key
   - `PORT`: 8000 (Railway will override this automatically)

4. **Configure Build**
   - Build Command: `pip install -r requirements_simple.txt`
   - Start Command: `uvicorn main_simple:app --host 0.0.0.0 --port $PORT`

5. **Deploy**
   - Railway will automatically deploy
   - Note your backend URL (e.g., `https://your-backend.railway.app`)

## Backend Deployment (Render - Alternative)

1. **Create `render.yaml` in project root**
```yaml
services:
  - type: web
    name: mockmentor-backend
    env: python
    region: oregon
    buildCommand: "cd backend && pip install -r requirements_simple.txt"
    startCommand: "cd backend && uvicorn main_simple:app --host 0.0.0.0 --port $PORT"
    envVars:
      - key: OPENROUTER_API_KEY
        sync: false
      - key: PYTHON_VERSION
        value: 3.10.0
```

2. **Deploy**
   - Go to [render.com](https://render.com)
   - Click "New +"
   - Select "Blueprint"
   - Connect your GitHub repository
   - Render will detect `render.yaml` and deploy automatically

## Environment Variables Summary

### Frontend (Vercel)
```env
NEXT_PUBLIC_API_URL=https://your-backend-url.com
NODE_ENV=production
```

### Backend (Railway/Render)
```env
OPENROUTER_API_KEY=your_actual_api_key
PORT=8000
```

## Post-Deployment Checklist

- [ ] Frontend is accessible
- [ ] Backend API is accessible (check `/docs` endpoint)
- [ ] Frontend can communicate with backend
- [ ] Interview creation works
- [ ] AI responses are streaming correctly
- [ ] Reports are generating properly
- [ ] Environment variables are set correctly
- [ ] CORS is configured properly (if needed)

## Custom Domain (Optional)

### Vercel
1. Go to Project Settings → Domains
2. Add your custom domain
3. Configure DNS records as instructed

### Railway
1. Go to Settings → Domains
2. Add custom domain
3. Configure DNS records

## Monitoring

### Vercel Analytics
- Automatically enabled for all deployments
- View at: Project → Analytics

### Railway Logs
- View at: Project → Deployments → Logs

## Troubleshooting

### Frontend can't reach backend
- Check `NEXT_PUBLIC_API_URL` is correct
- Verify backend is running
- Check CORS settings in backend

### Backend errors
- Check environment variables
- View deployment logs
- Verify OpenRouter API key is valid

### Build failures
- Check Node.js version (should be 18+)
- Check Python version (should be 3.10+)
- Verify all dependencies are in package.json/requirements.txt

## Scaling

### Frontend (Vercel)
- Automatically scales
- No configuration needed

### Backend (Railway)
- Upgrade plan for more resources
- Add horizontal scaling if needed

## Cost Estimates

### Free Tier
- **Vercel**: Free for personal projects
- **Railway**: $5 credit/month (enough for small projects)
- **OpenRouter**: Free tier available with Gemini Flash

### Paid Plans
- **Vercel Pro**: $20/month
- **Railway**: Pay-as-you-go ($0.000463/GB-hour)
- **OpenRouter**: Pay-per-token

## Security Checklist

- [ ] API keys are in environment variables (not in code)
- [ ] `.env` is in `.gitignore`
- [ ] CORS is properly configured
- [ ] Rate limiting is enabled (if needed)
- [ ] HTTPS is enabled (automatic on Vercel/Railway)

---

**Need help?** Open an issue on GitHub or contact support.
