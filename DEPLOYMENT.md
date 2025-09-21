# 🚀 PR Review Agent - Deployment Guide

Complete deployment guide for the PR Review Agent with Python backend and React frontend.

## 📋 Prerequisites

- **Docker & Docker Compose** (recommended)
- **Python 3.8+** (for local development)
- **Node.js 18+** (for local development)
- **Git tokens** for at least one platform (GitHub, GitLab, or Bitbucket)
- **Optional**: AI API keys (OpenAI or Anthropic)

## 🐳 Docker Deployment (Recommended)

### Quick Start

1. **Clone and setup**:
```bash
git clone <repository-url>
cd pr-review-agent
```

2. **Configure environment**:
```bash
cp env.example .env
# Edit .env with your tokens
```

3. **Start services**:
```bash
docker-compose up -d
```

4. **Access the application**:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/api/docs

### Environment Configuration

Create a `.env` file in the root directory:

```bash
# Required: At least one git platform token
GITHUB_TOKEN=your_github_token_here
GITLAB_TOKEN=your_gitlab_token_here
BITBUCKET_TOKEN=your_bitbucket_token_here

# Optional: AI integration
OPENAI_API_KEY=your_openai_key_here
ANTHROPIC_API_KEY=your_anthropic_key_here

# Optional: Custom configuration
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

### Service Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │   External      │
│   (Next.js)     │    │   (FastAPI)     │    │   Services      │
│   Port: 3000    │◄──►│   Port: 8000    │◄──►│   GitHub/etc    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │
         └───────────────────────┘
              Nginx Proxy
              Port: 80/443
```

## 🖥️ Local Development

### Backend Setup

1. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

2. **Configure environment**:
```bash
export GITHUB_TOKEN="your_token_here"
export OPENAI_API_KEY="your_key_here"  # Optional
```

3. **Start backend**:
```bash
python -m uvicorn api.main:app --reload --port 8000
```

4. **Verify backend**:
```bash
curl http://localhost:8000/api/health
```

### Frontend Setup

1. **Install Node.js dependencies**:
```bash
cd FRONTEND
npm install
```

2. **Configure environment**:
```bash
echo "NEXT_PUBLIC_API_URL=http://localhost:8000/api" > .env.local
```

3. **Start frontend**:
```bash
npm run dev
```

4. **Access frontend**:
Open http://localhost:3000

## 🌐 Production Deployment

### Using Docker Compose with Nginx

1. **Production configuration**:
```bash
# Use production profile
docker-compose --profile production up -d
```

2. **SSL Configuration** (optional):
```bash
# Add SSL certificates to ./ssl/ directory
# Update nginx.conf for HTTPS
```

3. **Environment variables**:
```bash
# Set production environment
export NODE_ENV=production
export GITHUB_TOKEN="prod_token"
```

### Cloud Deployment Options

#### AWS ECS

```yaml
# docker-compose.aws.yml
version: '3.8'
services:
  backend:
    image: your-registry/pr-review-backend:latest
    environment:
      - GITHUB_TOKEN=${GITHUB_TOKEN}
    deploy:
      replicas: 2
      resources:
        limits:
          memory: 1G
        reservations:
          memory: 512M
```

#### Google Cloud Run

```bash
# Build and deploy backend
gcloud builds submit --tag gcr.io/PROJECT_ID/pr-review-backend
gcloud run deploy --image gcr.io/PROJECT_ID/pr-review-backend --port 8000

# Build and deploy frontend
gcloud builds submit --tag gcr.io/PROJECT_ID/pr-review-frontend ./FRONTEND
gcloud run deploy --image gcr.io/PROJECT_ID/pr-review-frontend --port 3000
```

#### Kubernetes

```yaml
# k8s-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: pr-review-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: pr-review-backend
  template:
    metadata:
      labels:
        app: pr-review-backend
    spec:
      containers:
      - name: backend
        image: pr-review-backend:latest
        ports:
        - containerPort: 8000
        env:
        - name: GITHUB_TOKEN
          valueFrom:
            secretKeyRef:
              name: git-tokens
              key: github-token
```

## 🔧 Configuration

### Backend Configuration (`config.yaml`)

```yaml
servers:
  github:
    enabled: true
    base_url: "https://api.github.com"
    token_env: "GITHUB_TOKEN"
  
review:
  quality_checks:
    - "complexity"
    - "maintainability"
    - "security"
    - "style"
    - "performance"
  
  scoring:
    complexity: 0.25
    maintainability: 0.25
    security: 0.30
    style: 0.10
    performance: 0.10
  
  ai:
    enabled: true
    provider: "openai"
    model: "gpt-4"
```

### Frontend Configuration

```javascript
// FRONTEND/.env.local
NEXT_PUBLIC_API_URL=http://localhost:8000/api
NEXT_PUBLIC_ENVIRONMENT=production
```

## 📊 Monitoring & Logging

### Health Checks

- **Backend**: `GET /api/health`
- **Frontend**: `GET /`
- **Combined**: `GET /health` (via Nginx)

### Logging

```bash
# View logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Log locations in containers
# Backend: /app/logs/
# Frontend: stdout/stderr
# Nginx: /var/log/nginx/
```

### Metrics

```bash
# Backend metrics endpoint
curl http://localhost:8000/api/metrics

# Custom monitoring with Prometheus
# Add prometheus.yml configuration
```

## 🔒 Security

### Environment Variables

- Store sensitive tokens in environment variables
- Use Docker secrets in production
- Never commit tokens to version control

### Network Security

```bash
# Firewall rules (example)
ufw allow 22/tcp    # SSH
ufw allow 80/tcp    # HTTP
ufw allow 443/tcp   # HTTPS
ufw deny 8000/tcp   # Block direct backend access
ufw deny 3000/tcp   # Block direct frontend access
```

### API Security

- Rate limiting (configured in nginx.conf)
- CORS protection
- Input validation
- Authentication headers

## 🚨 Troubleshooting

### Common Issues

1. **Backend won't start**:
```bash
# Check Python dependencies
pip install -r requirements.txt

# Verify tokens
python -c "import os; print(os.getenv('GITHUB_TOKEN'))"

# Check logs
docker-compose logs backend
```

2. **Frontend can't connect to backend**:
```bash
# Verify backend is running
curl http://localhost:8000/api/health

# Check environment variables
echo $NEXT_PUBLIC_API_URL

# Check CORS settings in backend
```

3. **Analysis fails**:
```bash
# Test git provider connection
python main.py test-connection github

# Check API credentials
python main.py config-check

# Verify PR exists and is accessible
```

4. **Docker issues**:
```bash
# Rebuild containers
docker-compose down
docker-compose build --no-cache
docker-compose up -d

# Check container status
docker-compose ps
docker-compose logs
```

### Performance Optimization

1. **Backend**:
```python
# Increase worker processes
uvicorn api.main:app --workers 4 --port 8000
```

2. **Frontend**:
```bash
# Enable Next.js optimization
npm run build
npm run start
```

3. **Database** (if added):
```bash
# Add Redis for caching
docker run -d --name redis redis:alpine
```

## 📈 Scaling

### Horizontal Scaling

```yaml
# docker-compose.scale.yml
services:
  backend:
    deploy:
      replicas: 3
    
  frontend:
    deploy:
      replicas: 2
```

### Load Balancing

```nginx
# nginx.conf - upstream configuration
upstream backend {
    server backend_1:8000;
    server backend_2:8000;
    server backend_3:8000;
}
```

### Caching

```yaml
# Add Redis for caching
redis:
  image: redis:alpine
  ports:
    - "6379:6379"
```

## 🔄 CI/CD Integration

### GitHub Actions

```yaml
# .github/workflows/deploy.yml
name: Deploy PR Review Agent
on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    
    - name: Build and push Docker images
      run: |
        docker build -t pr-review-backend -f Dockerfile.backend .
        docker build -t pr-review-frontend -f FRONTEND/Dockerfile ./FRONTEND
    
    - name: Deploy to production
      run: |
        docker-compose -f docker-compose.prod.yml up -d
```

### GitLab CI

```yaml
# .gitlab-ci.yml
stages:
  - build
  - test
  - deploy

build:
  stage: build
  script:
    - docker build -t $CI_REGISTRY_IMAGE/backend -f Dockerfile.backend .
    - docker build -t $CI_REGISTRY_IMAGE/frontend -f FRONTEND/Dockerfile ./FRONTEND
```

## 🆘 Support

### Getting Help

1. **Check logs first**:
```bash
docker-compose logs -f
```

2. **Verify configuration**:
```bash
python main.py config-check
```

3. **Test components individually**:
```bash
# Test backend
curl http://localhost:8000/api/health

# Test frontend
curl http://localhost:3000
```

4. **Common commands**:
```bash
# Restart services
docker-compose restart

# Update services
docker-compose pull
docker-compose up -d

# Clean up
docker-compose down -v
docker system prune -a
```

---

**Happy deploying!** 🎉

For more help, check the main [README.md](README.md) or open an issue.
