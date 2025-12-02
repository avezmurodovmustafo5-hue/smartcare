# Deployment and CI/CD for SMARTCARE

## Deployment Architecture

```mermaid
graph TB
    subgraph "Development Environment"
        A[Local Django Server]
        B[Local React Dev Server]
        C[SQLite Database]
    end
    
    subgraph "Staging Environment"
        D[Gunicorn/uWSGI]
        E[Nginx]
        F[PostgreSQL]
        G[React Build]
        H[Redis Cache]
    end
    
    subgraph "Production Environment"
        I[Gunicorn/uWSGI Cluster]
        J[Nginx Load Balancer]
        K[PostgreSQL Cluster]
        L[React Production Build]
        M[Redis Cluster]
        N[CDN]
    end
    
    subgraph "CI/CD Pipeline"
        O[GitHub Actions]
        P[Code Quality Checks]
        Q[Tests]
        R[Build]
        S[Deploy to Staging]
        T[Deploy to Production]
    end
    
    A --> D
    B --> G
    C --> F
    
    O --> P
    P --> Q
    Q --> R
    R --> S
    S --> T
    
    D --> I
    E --> J
    F --> L
    G --> L
```

## Environment Configuration

### 1. Development Environment

#### Local Setup Script
```bash
#!/bin/bash
# setup-dev.sh

echo "Setting up development environment..."

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
npm install

# Create .env file
cat > .env << EOF
# Django Settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DATABASE_URL=sqlite:///db.sqlite3

# Redis (for development)
REDIS_URL=redis://localhost:6379/0

# Frontend
VITE_API_BASE_URL=http://localhost:8000/api

# Email (for development)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend

# Security
SECURE_SSL_REDIRECT=False
SESSION_COOKIE_SECURE=False
CSRF_COOKIE_SECURE=False
EOF

# Run migrations
python manage.py migrate

# Create superuser
echo "Creating superuser..."
python manage.py createsuperuser

# Start development servers
echo "Starting development servers..."
echo "Backend: python manage.py runserver"
echo "Frontend: npm run dev"
```

#### Docker Development Setup
```dockerfile
# Dockerfile.dev
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    postgresql-client \
    redis-tools \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy project files
COPY . .

# Expose ports
EXPOSE 8000 3000

# Start both servers
CMD ["./scripts/start-dev.sh"]
```

```yaml
# docker-compose.dev.yml
version: '3.8'

services:
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: smartcare_dev
      POSTGRES_USER: dev
      POSTGRES_PASSWORD: devpass
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  backend:
    build:
      context: .
      dockerfile: Dockerfile.dev
    volumes:
      - .:/app
    ports:
      - "8000:8000"
    environment:
      - DEBUG=True
      - DATABASE_URL=postgres://dev:devpass@db:5432/smartcare_dev
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - db
      - redis

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile.dev
    volumes:
      - ./frontend:/app
    ports:
      - "3000:3000"
    environment:
      - VITE_API_BASE_URL=http://localhost:8000/api

volumes:
  postgres_data:
```

### 2. Production Environment

#### Production Docker Configuration
```dockerfile
# Dockerfile
FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Collect static files
RUN python manage.py collectstatic --noinput --clear

# Create non-root user
RUN adduser --disabled-password --gecos '' appuser
RUN chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health/ || exit 1

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "smartcare.wsgi:application"]
```

```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: ${POSTGRES_DB}
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./backups:/backups
    ports:
      - "${DB_PORT}:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER}"]
      interval: 30s
      timeout: 10s
      retries: 3

  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data
    ports:
      - "${REDIS_PORT}:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 30s
      timeout: 10s
      retries: 3

  backend:
    build:
      context: .
      dockerfile: Dockerfile
    ports:
      - "${BACKEND_PORT}:8000"
    environment:
      - DEBUG=False
      - DATABASE_URL=${DATABASE_URL}
      - REDIS_URL=${REDIS_URL}
      - SECRET_KEY=${SECRET_KEY}
      - ALLOWED_HOSTS=${ALLOWED_HOSTS}
    volumes:
      - ./logs:/app/logs
      - ./media:/app/media
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_healthy
    restart: unless-stopped

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile.prod
    ports:
      - "${FRONTEND_PORT}:80"
    volumes:
      - ./logs:/var/log/nginx
    depends_on:
      - backend
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "${NGINX_PORT}:80"
      - "${NGINX_SSL_PORT}:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf
      - ./nginx/ssl:/etc/nginx/ssl
      - ./logs:/var/log/nginx
      - ./media:/app/media
    depends_on:
      - frontend
    restart: unless-stopped

volumes:
  postgres_data:
  redis_data:
```

#### Nginx Configuration
```nginx
# nginx/nginx.conf
events {
    worker_connections 1024;
}

http {
    upstream backend {
        server backend:8000;
    }

    upstream frontend {
        server frontend:80;
    }

    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
    limit_req_zone $binary_remote_addr zone=login:10m rate=5r/m;

    # Gzip compression
    gzip on;
    gzip_vary on;
    gzip_min_length 1000;
    gzip_proxied any;
    gzip_comp_level 6;
    gzip_types
        text/plain
        text/css
        text/xml
        text/javascript
        application/json
        application/javascript
        application/xml+rss
        application/atom+xml
        image/svg+xml;

    # Security headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Referrer-Policy "same-origin";

    server {
        listen 80;
        server_name localhost;

        # Redirect HTTP to HTTPS
        return 301 https://$server_name$request_uri;
    }

    server {
        listen 443 ssl http2;
        server_name localhost;

        # SSL configuration
        ssl_certificate /etc/nginx/ssl/cert.pem;
        ssl_certificate_key /etc/nginx/ssl/key.pem;
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;

        # Static files
        location /static/ {
            alias /app/staticfiles/;
            expires 1y;
            add_header Cache-Control "public, immutable";
        }

        # Media files
        location /media/ {
            alias /app/media/;
            expires 1M;
            add_header Cache-Control "public";
        }

        # API endpoints
        location /api/ {
            limit_req zone=api burst=20 nodelay;
            
            proxy_pass http://backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # Login endpoint (stricter rate limiting)
        location /api/auth/login/ {
            limit_req zone=login burst=5 nodelay;
            
            proxy_pass http://backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # Frontend
        location / {
            proxy_pass http://frontend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }
}
```

## CI/CD Pipeline

### GitHub Actions Workflow

#### 1. Development Workflow
```yaml
# .github/workflows/development.yml
name: Development Workflow

on:
  push:
    branches: [ develop ]
  pull_request:
    branches: [ develop ]

jobs:
  code-quality:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install flake8 black isort mypy
    
    - name: Lint with flake8
      run: |
        flake8 apps/ --count --select=E9,F63,F7,F82 --show-source --statistics
        flake8 apps/ --count --exit-zero --max-complexity=10 --max-line-length=127 --statistics
    
    - name: Format check with black
      run: black --check apps/
    
    - name: Import sorting check with isort
      run: isort --check-only apps/
    
    - name: Type check with mypy
      run: mypy apps/

  tests:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_PASSWORD: postgres
          POSTGRES_DB: test_db
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
        ports:
          - 5432:5432
      
      redis:
        image: redis:7
        options: >-
          --health-cmd "redis-cli ping"
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
        ports:
          - 6379:6379
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install pytest pytest-django pytest-cov
    
    - name: Run tests
      env:
        DATABASE_URL: postgres://postgres:postgres@localhost:5432/test_db
        REDIS_URL: redis://localhost:6379/0
        SECRET_KEY: test-secret-key
        DEBUG: False
      run: |
        python manage.py migrate
        pytest apps/ --cov=apps --cov-report=xml
    
    - name: Upload coverage to Codecov
      uses: codecov/codecov-action@v3
      with:
        file: ./coverage.xml
        flags: unittests
        name: codecov-umbrella

  frontend-tests:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Node.js
      uses: actions/setup-node@v3
      with:
        node-version: '18'
        cache: 'npm'
    
    - name: Install dependencies
      run: npm install
    
    - name: Run linting
      run: npm run lint
    
    - name: Run type checking
      run: npm run typecheck
    
    - name: Run tests
      run: npm test -- --coverage --watchAll=false

  build:
    runs-on: ubuntu-latest
    needs: [code-quality, tests, frontend-tests]
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Build Docker image
      run: |
        docker build -t smartcare-backend:latest .
        docker build -f frontend/Dockerfile.prod -t smartcare-frontend:latest .
    
    - name: Run security scan
      run: |
        docker run --rm -v /var/run/docker.sock:/var/run/docker.sock \
          -v $(pwd):/tmp/scan \
          aquasec/trivy image smartcare-backend:latest
```

#### 2. Staging Deployment
```yaml
# .github/workflows/staging.yml
name: Deploy to Staging

on:
  push:
    branches: [ develop ]
  workflow_run:
    workflows: ["Development Workflow"]
    types:
      - completed
    branches: [ develop ]

jobs:
  deploy-staging:
    runs-on: ubuntu-latest
    if: github.event.workflow_run.conclusion == 'success'
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Deploy to staging
      uses: appleboy/ssh-action@v1.0.0
      with:
        host: ${{ secrets.STAGING_HOST }}
        username: ${{ secrets.STAGING_USER }}
        key: ${{ secrets.STAGING_SSH_KEY }}
        script: |
          cd /opt/smartcare-staging
          git pull origin develop
          
          # Update environment variables
          echo "${{ secrets.STAGING_ENV }}" > .env
          
          # Build and deploy
          docker-compose -f docker-compose.staging.yml down
          docker-compose -f docker-compose.staging.yml build --no-cache
          docker-compose -f docker-compose.staging.yml up -d
          
          # Run migrations
          docker-compose -f docker-compose.staging.yml exec -T backend python manage.py migrate
          
          # Create superuser if needed
          docker-compose -f docker-compose.staging.yml exec -T backend python manage.py createsuperuser --noinput --username admin --email admin@staging.com || true
    
    - name: Run smoke tests
      run: |
        sleep 30  # Wait for services to be ready
        curl -f ${{ secrets.STAGING_URL }}/health/ || exit 1
        curl -f ${{ secrets.STAGING_URL }}/api/auth/login/ || exit 1
    
    - name: Notify deployment
      uses: 8398a7/action-slack@v3
      with:
        status: ${{ job.status }}
        channel: '#deployments'
        webhook_url: ${{ secrets.SLACK_WEBHOOK }}
      env:
        SLACK_WEBHOOK_URL: ${{ secrets.SLACK_WEBHOOK }}
```

#### 3. Production Deployment
```yaml
# .github/workflows/production.yml
name: Deploy to Production

on:
  push:
    branches: [ main ]
  workflow_run:
    workflows: ["Deploy to Staging"]
    types:
      - completed
    branches: [ develop ]

jobs:
  deploy-production:
    runs-on: ubuntu-latest
    environment: production
    needs: deploy-staging
    if: github.ref == 'refs/heads/main' && github.event.workflow_run.conclusion == 'success'
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Deploy to production
      uses: appleboy/ssh-action@v1.0.0
      with:
        host: ${{ secrets.PRODUCTION_HOST }}
        username: ${{ secrets.PRODUCTION_USER }}
        key: ${{ secrets.PRODUCTION_SSH_KEY }}
        script: |
          cd /opt/smartcare-production
          git pull origin main
          
          # Update environment variables
          echo "${{ secrets.PRODUCTION_ENV }}" > .env
          
          # Blue-Green deployment
          docker-compose -f docker-compose.prod.yml pull
          
          # Update backend
          docker-compose -f docker-compose.prod.yml up -d backend
          
          # Wait for health check
          sleep 30
          curl -f http://localhost:8000/health/
          
          # Update frontend
          docker-compose -f docker-compose.prod.yml up -d frontend
          
          # Update nginx
          docker-compose -f docker-compose.prod.yml up -d nginx
          
          # Run migrations
          docker-compose -f docker-compose.prod.yml exec -T backend python manage.py migrate
          
          # Collect static files
          docker-compose -f docker-compose.prod.yml exec -T backend python manage.py collectstatic --noinput
    
    - name: Run health checks
      run: |
        sleep 60  # Wait for all services to be ready
        curl -f ${{ secrets.PRODUCTION_URL }}/health/
        curl -f ${{ secrets.PRODUCTION_URL }}/api/auth/login/
        curl -f ${{ secrets.PRODUCTION_URL }}/api/kindergartens/
    
    - name: Create deployment artifact
      run: |
        echo "Deployment completed at $(date)" > deployment-info.txt
        echo "Commit: ${{ github.sha }}" >> deployment-info.txt
        echo "Branch: ${{ github.ref }}" >> deployment-info.txt
        echo "Author: ${{ github.actor }}" >> deployment-info.txt
    
    - name: Notify deployment
      uses: 8398a7/action-slack@v3
      with:
        status: ${{ job.status }}
        channel: '#deployments'
        webhook_url: ${{ secrets.SLACK_WEBHOOK }}
        text: |
          Production deployment completed!
          Commit: ${{ github.sha }}
          URL: ${{ secrets.PRODUCTION_URL }}
      env:
        SLACK_WEBHOOK_URL: ${{ secrets.SLACK_WEBHOOK }}
```

## Monitoring and Logging

### 1. Application Monitoring

#### Health Check Endpoint
```python
# apps/health/views.py
from django.http import JsonResponse
from django.views import View
from django.db import connection
from redis import Redis
import requests
import os

class HealthCheckView(View):
    def get(self, request):
        health_status = {
            'status': 'healthy',
            'timestamp': timezone.now().isoformat(),
            'services': {}
        }
        
        # Check database
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                health_status['services']['database'] = 'healthy'
        except Exception as e:
            health_status['services']['database'] = f'unhealthy: {str(e)}'
            health_status['status'] = 'unhealthy'
        
        # Check Redis
        try:
            redis_client = Redis.from_url(os.environ.get('REDIS_URL', 'redis://localhost:6379/0'))
            redis_client.ping()
            health_status['services']['redis'] = 'healthy'
        except Exception as e:
            health_status['services']['redis'] = f'unhealthy: {str(e)}'
            health_status['status'] = 'unhealthy'
        
        # Check external services
        try:
            # Example: Check email service
            response = requests.get('https://api.sendgrid.com/v3/user/profile', timeout=5)
            health_status['services']['email'] = 'healthy' if response.status_code == 200 else 'unhealthy'
        except Exception as e:
            health_status['services']['email'] = f'unhealthy: {str(e)}'
        
        status_code = 200 if health_status['status'] == 'healthy' else 503
        return JsonResponse(health_status, status=status_code)

# URL configuration
urlpatterns = [
    path('health/', HealthCheckView.as_view(), name='health_check'),
]
```

#### Metrics Collection
```python
# apps/monitoring/metrics.py
from django.utils import timezone
from prometheus_client import Counter, Histogram, Gauge
import time
import functools

# Metrics
REQUEST_COUNT = Counter('django_requests_total', 'Total requests', ['method', 'endpoint', 'status'])
REQUEST_DURATION = Histogram('django_request_duration_seconds', 'Request duration')
ACTIVE_USERS = Gauge('django_active_users', 'Active users')

def track_request_metrics(view_func):
    @functools.wraps(view_func)
    def wrapper(request, *args, **kwargs):
        start_time = time.time()
        
        try:
            response = view_func(request, *args, **kwargs)
            status_code = response.status_code
        except Exception as e:
            status_code = 500
            raise
        finally:
            # Record metrics
            duration = time.time() - start_time
            REQUEST_DURATION.observe(duration)
            REQUEST_COUNT.labels(
                method=request.method,
                endpoint=request.path,
                status=status_code
            ).inc()
        
        return response
    
    return wrapper

# Usage
@track_request_metrics
def my_view(request):
    return JsonResponse({'status': 'ok'})
```

### 2. Log Management

#### Django Logging Configuration
```python
# settings.py
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
        'json': {
            '()': 'pythonjsonlogger.jsonlogger.JsonFormatter',
            'format': '%(asctime)s %(name)s %(levelname)s %(message)s'
        }
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': BASE_DIR / 'logs/django.log',
            'maxBytes': 1024*1024*10,  # 10MB
            'backupCount': 5,
            'formatter': 'verbose',
        },
        'audit_file': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': BASE_DIR / 'logs/audit.log',
            'maxBytes': 1024*1024*10,  # 10MB
            'backupCount': 10,
            'formatter': 'json',
        },
        'console': {
            'level': 'DEBUG',
            'class': 'logging.StreamHandler',
            'formatter': 'simple'
        },
        'security': {
            'level': 'WARNING',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': BASE_DIR / 'logs/security.log',
            'maxBytes': 1024*1024*5,  # 5MB
            'backupCount': 3,
            'formatter': 'json',
        }
    },
    'root': {
        'handlers': ['console', 'file'],
        'level': 'INFO',
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'INFO',
            'propagate': False,
        },
        'audit': {
            'handlers': ['audit_file'],
            'level': 'INFO',
            'propagate': False,
        },
        'security': {
            'handlers': ['security', 'console'],
            'level': 'WARNING',
            'propagate': False,
        },
        'apps': {
            'handlers': ['file', 'console'],
            'level': 'DEBUG',
            'propagate': False,
        }
    },
}

# Audit logger
import logging
audit_logger = logging.getLogger('audit')
security_logger = logging.getLogger('security')
```

#### Custom Log Filters
```python
# apps/logging/filters.py
import logging
from django.conf import settings

class SecurityFilter(logging.Filter):
    def filter(self, record):
        # Only log security-related messages
        security_keywords = ['login', 'logout', 'authentication', 'authorization', 'permission', 'csrf']
        message = record.getMessage().lower()
        
        return any(keyword in message for keyword in security_keywords)

class SensitiveDataFilter(logging.Filter):
    def filter(self, record):
        # Remove sensitive data from logs
        sensitive_fields = ['password', 'token', 'secret', 'key']
        
        if hasattr(record, 'msg'):
            for field in sensitive_fields:
                if field in str(record.msg).lower():
                    record.msg = str(record.msg).replace(field, '***FILTERED***')
        
        return True
```

### 3. Backup and Recovery

#### Database Backup Script
```bash
#!/bin/bash
# backup.sh

BACKUP_DIR="/backups"
DATE=$(date +%Y%m%d_%H%M%S)
DB_NAME="smartcare"
DB_USER="postgres"
DB_HOST="localhost"
DB_PORT="5432"

# Create backup directory
mkdir -p $BACKUP_DIR

# Create backup
pg_dump -h $DB_HOST -p $DB_PORT -U $DB_USER -d $DB_NAME \
    --verbose --clean --no-owner --no-privileges \
    | gzip > $BACKUP_DIR/${DB_NAME}_${DATE}.sql.gz

# Keep only last 30 backups
find $BACKUP_DIR -name "*.sql.gz" -type f -mtime +30 -delete

# Upload to cloud storage (example with AWS S3)
if [ -n "$AWS_ACCESS_KEY_ID" ]; then
    aws s3 cp $BACKUP_DIR/${DB_NAME}_${DATE}.sql.gz s3://smartcare-backups/daily/
fi

echo "Backup completed: ${DB_NAME}_${DATE}.sql.gz"
```

#### Automated Backup with Cron
```bash
# Add to crontab
# Daily backup at 2 AM
0 2 * * * /path/to/backup.sh

# Weekly full backup on Sundays at 3 AM
0 3 * * 0 /path/to/backup.sh --full

# Monthly backup on 1st of month at 4 AM
0 4 1 * * /path/to/backup.sh --monthly
```

## Performance Optimization

### 1. Caching Strategy

#### Redis Caching Configuration
```python
# settings.py
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': os.environ.get('REDIS_URL', 'redis://localhost:6379/1'),
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        },
        'KEY_PREFIX': 'smartcare',
        'TIMEOUT': 300,  # 5 minutes
    }
}

# Cache usage examples
from django.core.cache import cache
from django.views.decorators.cache import cache_page
from django.utils.decorators import method_decorator

# View-level caching
@cache_page(60 * 15)  # Cache for 15 minutes
def kindergarten_list(request):
    kindergartens = Kindergarten.objects.all()
    return render(request, 'kindergartens.html', {'kindergartens': kindergartens})

# Method-level caching
class KindergartenViewSet(viewsets.ModelViewSet):
    @method_decorator(cache_page(60 * 15))
    def list(self, request):
        return super().list(request)
    
    def retrieve(self, request, pk=None):
        cache_key = f'kindergarten_{pk}'
        kindergarten = cache.get(cache_key)
        
        if not kindergarten:
            kindergarten = self.get_object()
            cache.set(cache_key, kindergarten, 60 * 30)  # Cache for 30 minutes
        
        serializer = self.get_serializer(kindergarten)
        return Response(serializer.data)

# Template fragment caching
# In template:
# {% load cache %}
# {% cache 500 sidebar request.user.username %}
#     ... sidebar content ...
# {% endcache %}
```

#### Database Query Optimization
```python
# apps/kindergartens/views.py
from django.db.models import Prefetch, Count, Q
from django.core.cache import cache

class OptimizedKindergartenViewSet(viewsets.ModelViewSet):
    def get_queryset(self):
        # Use select_related for foreign keys
        # Use prefetch_related for many-to-many relationships
        return Kindergarten.objects.select_related('director').prefetch_related(
            Prefetch(
                'groups',
                queryset=Group.objects.select_related('educator').annotate(
                    children_count=Count('children')
                )
            )
        ).annotate(
            groups_count=Count('groups'),
            children_count=Count('groups__children', distinct=True)
        )
    
    @action(detail=False, methods=['get'])
    def search(self, request):
        query = request.GET.get('q', '')
        
        # Use cache for search results
        cache_key = f'kindergarten_search_{query}'
        results = cache.get(cache_key)
        
        if not results:
            results = self.get_queryset().filter(
                Q(name__icontains=query) |
                Q(address__city__icontains=query) |
                Q(address__region__icontains=query)
            )[:20]
            
            # Cache for 10 minutes
            cache.set(cache_key, results, 600)
        
        serializer = self.get_serializer(results, many=True)
        return Response(serializer.data)
```

### 2. Frontend Optimization

#### React Performance Optimization
```typescript
// src/components/KindergartenList.tsx
import React, { useMemo, useCallback } from 'react';
import { useQuery } from '@tanstack/react-query';
import { DataTable } from './common/DataTable';

const KindergartenList: React.FC = () => {
    const [filters, setFilters] = useState<Filters>({});
    const [pagination, setPagination] = useState<Pagination>({ page: 1, pageSize: 20 });
    
    // Memoize expensive calculations
    const filteredData = useMemo(() => {
        return data.filter(item => 
            Object.entries(filters).every(([key, value]) => 
                item[key as keyof typeof item] === value
            )
        );
    }, [data, filters]);
    
    // Memoize callback functions
    const handleRowClick = useCallback((row: Kindergarten) => {
        navigate(`/kindergartens/${row.id}`);
    }, []);
    
    const columns = useMemo(() => [
        { key: 'name', title: 'Name' },
        { key: 'type', title: 'Type' },
        { key: 'address.city', title: 'City' },
        { key: 'director.name', title: 'Director' },
    ], []);
    
    return (
        <DataTable
            columns={columns}
            data={filteredData}
            onRowClick={handleRowClick}
            pagination={pagination}
            onPaginationChange={setPagination}
        />
    );
};

// Virtualization for long lists
import { FixedSizeList as List } from 'react-window';

const VirtualizedKindergartenList: React.FC = ({ data }) => {
    const Row = useCallback(({ index, style, data }) => (
        <div style={style}>
            <KindergartenCard kindergarten={data[index]} />
        </div>
    ), []);
    
    return (
        <List
            height={600}
            itemCount={data.length}
            itemSize={120}
            itemData={data}
        >
            {Row}
        </List>
    );
};
```

#### Image Optimization
```typescript
// src/components/Image.tsx
import React, { useState } from 'react';

interface ImageProps {
    src: string;
    alt: string;
    className?: string;
    placeholder?: string;
}

const OptimizedImage: React.FC<ImageProps> = ({ 
    src, 
    alt, 
    className, 
    placeholder 
}) => {
    const [loaded, setLoaded] = useState(false);
    const [error, setError] = useState(false);
    
    return (
        <div className={`image-container ${className}`}>
            {!loaded && placeholder && (
                <img 
                    src={placeholder} 
                    alt={alt} 
                    className="placeholder"
                />
            )}
            
            <img
                src={src}
                alt={alt}
                onLoad={() => setLoaded(true)}
                onError={() => setError(true)}
                style={{ display: loaded ? 'block' : 'none' }}
            />
            
            {error && (
                <div className="image-error">
                    Failed to load image
                </div>
            )}
        </div>
    );
};
```

## Security in Production

### 1. SSL/TLS Configuration
```bash
# Generate SSL certificates
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
    -keyout nginx/ssl/key.pem \
    -out nginx/ssl/cert.pem

# Or use Let's Encrypt with Certbot
certbot --nginx -d yourdomain.com
```

### 2. Environment Variables Security
```bash
# .env.production.example
# Copy this file to .env.production and fill in your values

# Django
SECRET_KEY=your-super-secret-key-here
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database
DATABASE_URL=postgres://user:password@host:port/dbname

# Redis
REDIS_URL=redis://host:port/db

# Email
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

# Security
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
SECURE_BROWSER_XSS_FILTER=True
SECURE_CONTENT_TYPE_NOSNIFF=True
SECURE_HSTS_SECONDS=31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS=True
SECURE_HSTS_PRELOAD=True

# Monitoring
SENTRY_DSN=https://your-sentry-dsn@sentry.io/project-id

# External APIs
SENDGRID_API_KEY=your-sendgrid-api-key
```

### 3. Database Security
```sql
-- Create database user with minimal privileges
CREATE USER smartcare_user WITH PASSWORD 'secure_password';
CREATE DATABASE smartcare_production OWNER smartcare_user;

-- Grant only necessary privileges
GRANT CONNECT ON DATABASE smartcare_production TO smartcare_user;
GRANT USAGE ON SCHEMA public TO smartcare_user;
GRANT CREATE ON SCHEMA public TO smartcare_user;

-- Grant privileges on all current and future tables
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO smartcare_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO smartcare_user;

-- Grant privileges on sequences for auto-increment fields
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO smartcare_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT USAGE, SELECT ON SEQUENCES TO smartcare_user;
```

This comprehensive deployment and CI/CD documentation provides a complete guide for setting up, deploying, and maintaining the SMARTCARE application in different environments with proper monitoring, security, and performance optimization.