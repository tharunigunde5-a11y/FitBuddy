# FitBuddy AI Agent - Deployment Guide

This guide provides step-by-step instructions for deploying FitBuddy on various platforms.

## Table of Contents
1. [Local Development](#local-development)
2. [Docker Deployment](#docker-deployment)
3. [Render.com Deployment](#rendercom-deployment)
4. [Heroku Deployment](#heroku-deployment)
5. [AWS Deployment](#aws-deployment)
6. [Production Checklist](#production-checklist)

---

## Local Development

### Using Python venv (Recommended for Development)

1. **Clone the repository**
```bash
git clone <repository-url>
cd fitbuddy-ai-agent
```

2. **Run setup script**

**On macOS/Linux:**
```bash
chmod +x setup.sh
./setup.sh
```

**On Windows:**
```bash
setup.bat
```

3. **Or manual setup:**

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env
# Edit .env and add your API keys

# Initialize database
python3 << 'EOF'
from database import Base, engine
Base.metadata.create_all(bind=engine)
EOF
```

4. **Start the backend**
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

5. **Start frontend (in another terminal)**
```bash
# Using Python
python3 -m http.server 8080

# Or using Node.js
npx http-server -p 8080
```

6. **Access the application**
- Frontend: http://localhost:8080/index.html
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

---

## Docker Deployment

### Using Docker (Recommended for Production)

1. **Prerequisites**
- Install Docker: https://docs.docker.com/get-docker/
- Install Docker Compose: https://docs.docker.com/compose/install/

2. **Set environment variables**
```bash
cp .env.example .env
# Edit .env with your API keys
```

3. **Build and run with Docker Compose**
```bash
docker-compose up -d
```

This will:
- Build the FitBuddy API image
- Create a PostgreSQL database container
- Start both services on their respective ports

4. **Access the application**
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

5. **Check logs**
```bash
# API logs
docker-compose logs api

# Database logs
docker-compose logs db
```

6. **Stop containers**
```bash
docker-compose down
```

### Building Docker Image Manually

```bash
# Build image
docker build -t fitbuddy:latest .

# Run container
docker run -d \
  -p 8000:8000 \
  -e GROQ_API_KEY=your_key \
  -e API_NINJAS_API_KEY=your_key \
  -e JWT_SECRET_KEY=your_secret \
  --name fitbuddy-api \
  fitbuddy:latest

# View logs
docker logs fitbuddy-api
```

---

## Render.com Deployment

### Step-by-Step Render Deployment

1. **Create Render Account**
   - Visit https://render.com
   - Sign up with GitHub, GitLab, or Google

2. **Connect Your Repository**
   - Click "New +" → "Web Service"
   - Select your GitHub repository containing FitBuddy
   - Choose branch to deploy (main/master)

3. **Configure Build Settings**
   - **Name**: fitbuddy-api
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`

4. **Set Environment Variables**
   Click "Add Environment Variable" for each:
   - `GROQ_API_KEY`: Your Groq API key
   - `API_NINJAS_API_KEY`: Your API Ninjas key
   - `JWT_SECRET_KEY`: Strong random string (generate: `openssl rand -hex 32`)
   - `ENVIRONMENT`: `production`
   - `DATABASE_URL`: (Skip for SQLite, or add PostgreSQL URL)

5. **Create PostgreSQL Database (Optional)**
   - Click "New +" → "PostgreSQL"
   - Name: fitbuddy-db
   - Region: Select closest region
   - Render will provide DATABASE_URL automatically

6. **Deploy**
   - Click "Create Web Service"
   - Render will automatically build and deploy
   - Monitor deployment progress in logs

7. **Verify Deployment**
   - Visit `https://your-app-name.onrender.com/health`
   - Should return JSON with status: "ok"

### Render Database Backup

```bash
# Connect to Postgres from Render
psql postgresql://user:password@host:port/database
```

### Render Deployment URL

Your application will be available at:
```
https://your-app-name.onrender.com
```

Update frontend API_BASE_URL in script.js:
```javascript
const API_BASE_URL = 'https://your-app-name.onrender.com';
```

---

## Heroku Deployment

### Step-by-Step Heroku Deployment

1. **Create Heroku Account**
   - Visit https://www.heroku.com
   - Sign up

2. **Install Heroku CLI**
   ```bash
   # macOS
   brew tap heroku/brew && brew install heroku

   # Ubuntu
   curl https://cli-assets.heroku.com/install-ubuntu.sh | sh

   # Windows
   # Download from https://cli-assets.heroku.com/heroku-x64.exe
   ```

3. **Login to Heroku**
   ```bash
   heroku login
   ```

4. **Create Procfile**
   Create a file named `Procfile` in the root directory:
   ```
   web: uvicorn main:app --host 0.0.0.0 --port $PORT
   ```

5. **Create runtime.txt**
   Create a file named `runtime.txt`:
   ```
   python-3.11.7
   ```

6. **Create and Deploy**
   ```bash
   # Create Heroku app
   heroku create fitbuddy-ai

   # Set environment variables
   heroku config:set GROQ_API_KEY=your_key
   heroku config:set API_NINJAS_API_KEY=your_key
   heroku config:set JWT_SECRET_KEY=your_secret

   # Deploy
   git push heroku main

   # View logs
   heroku logs --tail
   ```

7. **Verify**
   ```bash
   heroku open
   ```

---

## AWS Deployment

### Elastic Beanstalk Deployment

1. **Install AWS CLI**
   ```bash
   pip install awsebcli
   ```

2. **Initialize EB**
   ```bash
   eb init -p python-3.11 fitbuddy
   ```

3. **Create Environment**
   ```bash
   eb create fitbuddy-env
   ```

4. **Set Environment Variables**
   ```bash
   eb setenv GROQ_API_KEY=your_key
   eb setenv API_NINJAS_API_KEY=your_key
   eb setenv JWT_SECRET_KEY=your_secret
   ```

5. **Deploy**
   ```bash
   eb deploy
   ```

6. **View Application**
   ```bash
   eb open
   ```

### EC2 Deployment (Manual)

1. **Launch EC2 Instance**
   - Ubuntu 20.04 or later
   - Allow HTTP (80), HTTPS (443), SSH (22)

2. **SSH into Instance**
   ```bash
   ssh -i key.pem ubuntu@instance-ip
   ```

3. **Install Dependencies**
   ```bash
   sudo apt update
   sudo apt install python3 python3-pip git nginx

   # Install Python packages
   pip3 install -r requirements.txt
   ```

4. **Configure Nginx**
   Create `/etc/nginx/sites-available/fitbuddy`:
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;

       location / {
           proxy_pass http://127.0.0.1:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

5. **Enable Site**
   ```bash
   sudo ln -s /etc/nginx/sites-available/fitbuddy /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx
   ```

6. **Run FitBuddy**
   ```bash
   uvicorn main:app --host 127.0.0.1 --port 8000
   ```

---

## Production Checklist

### Security

- [ ] Change `JWT_SECRET_KEY` to a strong random value
- [ ] Enable HTTPS/SSL certificates (Let's Encrypt)
- [ ] Configure CORS for your domain only
- [ ] Set `DEBUG=False`
- [ ] Use environment variables for all secrets
- [ ] Implement rate limiting
- [ ] Enable database encryption
- [ ] Use strong passwords for all accounts
- [ ] Implement CORS properly
- [ ] Set secure headers (HSTS, CSP, etc.)

### Database

- [ ] Use PostgreSQL (not SQLite) in production
- [ ] Enable database backups
- [ ] Set up automated backups (daily)
- [ ] Test backup restoration process
- [ ] Monitor database performance
- [ ] Set up database indexes
- [ ] Enable query logging

### Monitoring & Logging

- [ ] Set up application logging
- [ ] Configure error tracking (Sentry)
- [ ] Monitor API response times
- [ ] Set up uptime monitoring
- [ ] Configure alerts for errors
- [ ] Monitor resource usage (CPU, memory)
- [ ] Set up log aggregation

### Performance

- [ ] Enable caching (Redis)
- [ ] Optimize database queries
- [ ] Use CDN for static assets
- [ ] Enable gzip compression
- [ ] Implement rate limiting
- [ ] Load testing before launch

### Deployment

- [ ] Test all features before production
- [ ] Set up continuous integration/deployment
- [ ] Automated testing pipeline
- [ ] Database migration strategy
- [ ] Rollback plan
- [ ] Health check endpoint

### Documentation

- [ ] API documentation
- [ ] Deployment procedures
- [ ] Incident response plan
- [ ] Database schema documentation
- [ ] Environment variable documentation

---

## Environment Variables for Production

```env
# API Keys (from external services)
GROQ_API_KEY=your_groq_api_key
API_NINJAS_API_KEY=your_api_ninjas_key

# Database
DATABASE_URL=postgresql://user:password@host:5432/fitbuddy

# Security
JWT_SECRET_KEY=generate-with-openssl-rand-hex-32
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=43200  # 30 days

# Application
DEBUG=False
ENVIRONMENT=production
LOG_LEVEL=INFO

# CORS
ALLOWED_ORIGINS=https://your-domain.com

# Optional
SENTRY_DSN=your_sentry_dsn_for_error_tracking
REDIS_URL=redis://host:6379/0
```

---

## Troubleshooting Deployments

### Render Deployment Issues

**Service won't start:**
```bash
# Check logs in Render dashboard
# Verify all environment variables are set
# Ensure Python version is correct
```

**Database connection error:**
```bash
# Add PostgreSQL database first
# Use the DATABASE_URL provided by Render
# Don't use SQLite in production on Render
```

### Heroku Issues

**Buildpack issues:**
```bash
heroku buildpacks --app your-app
```

**Check dynos:**
```bash
heroku ps --app your-app
```

### AWS Issues

**EC2 connectivity:**
```bash
# Check security groups allow SSH, HTTP, HTTPS
# Verify elastic IP is assigned
# Check SSH key permissions
```

---

## Performance Tuning

### Database Optimization

```sql
-- Create indexes for frequent queries
CREATE INDEX idx_user_email ON users(email);
CREATE INDEX idx_memory_user ON memory(user_id);
CREATE INDEX idx_history_user ON workout_history(user_id);
```

### Caching Strategy

```python
# Implement Redis caching
from functools import lru_cache

@lru_cache(maxsize=128)
def get_user_profile(user_id):
    # Cached function
    pass
```

### Load Balancing

- Use load balancer for multiple API instances
- Scale horizontally
- Monitor performance metrics

---

## Backup & Recovery

### Database Backups

```bash
# PostgreSQL backup
pg_dump postgresql://user:password@host/database > backup.sql

# Restore
psql postgresql://user:password@host/database < backup.sql
```

### Automated Backups

- Configure daily database backups
- Store backups in S3 or external storage
- Test restoration procedure monthly

---

## Support

For deployment issues:
1. Check logs in your deployment platform
2. Verify all environment variables
3. Test locally first
4. Review deployment guide
5. Check API service status

Good luck deploying FitBuddy! 🚀
