# SocialPulse Setup Guide

## Quick Setup (Recommended)

1. **Run the setup script:**
   ```bash
   ./setup.sh
   ```

2. **Configure Instagram API:**
   - Edit the `.env` file with your Instagram credentials
   - Follow the prompts in the setup script

## Manual Setup

### 1. Instagram Developer Setup

1. Go to [Facebook Developers](https://developers.facebook.com/)
2. Create a new app
3. Add "Instagram Basic Display" product
4. Configure OAuth redirect URI: `http://localhost:8000/auth/callback`
5. Note your Client ID and Client Secret

### 2. Environment Configuration

```bash
cp .env.example .env
```

Edit `.env` with your credentials:
```env
INSTAGRAM_CLIENT_ID=your_instagram_client_id_here
INSTAGRAM_CLIENT_SECRET=your_instagram_client_secret_here
SECRET_KEY=your_generated_secret_key_here
```

Generate a secure secret key:
```bash
openssl rand -hex 32
```

### 3. Launch Application

```bash
# Build and start all services
docker-compose up --build

# Or run in background
docker-compose up --build -d
```

### 4. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Database**: localhost:5432 (postgres/postgres)
- **Redis**: localhost:6379

## Development Mode

### Backend Development
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend Development
```bash
cd frontend
npm install
npm run dev
```

### Database Migrations
```bash
cd backend
# Create migration
alembic revision --autogenerate -m "Add new table"

# Apply migrations
alembic upgrade head
```

## Testing

### Run Backend Tests
```bash
cd backend
pytest -v
```

### Run Frontend Tests
```bash
cd frontend
npm test
```

### Linting
```bash
# Backend
cd backend
black app tests
flake8 app

# Frontend
cd frontend
npm run lint
```

## Troubleshooting

### Common Issues

1. **Port conflicts**: Make sure ports 3000, 8000, 8001, 5432, 6379 are available
2. **Instagram API**: Ensure your app is in "Live" mode for production
3. **File permissions**: Make sure uploads directory is writable
4. **Token issues**: Check Instagram token expiration and refresh logic

### Logs
```bash
# View all service logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f celery-worker
```

### Reset Database
```bash
docker-compose down -v
docker-compose up --build
```

## Production Deployment

1. **Use production compose file:**
   ```bash
   docker-compose -f docker-compose.prod.yml up --build
   ```

2. **Set production environment variables:**
   ```env
   DATABASE_URL=postgresql://user:password@prod-host:5432/dbname
   REDIS_URL=redis://prod-host:6379/0
   SECRET_KEY=production-secret-key
   INSTAGRAM_CLIENT_ID=production-client-id
   INSTAGRAM_CLIENT_SECRET=production-client-secret
   ```

3. **Configure domain and SSL:**
   - Update nginx configuration
   - Set up SSL certificates
   - Configure proper domain names

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │    Backend      │    │    Database     │
│   (React)       │◄──►│   (FastAPI)     │◄──►│  (PostgreSQL)   │
│   Port 3000     │    │   Port 8000     │    │   Port 5432     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │              ┌─────────────────┐              │
         │              │   FFmpeg Svc    │              │
         │              │   Port 8001     │              │
         │              └─────────────────┘              │
         │                       │                       │
         │              ┌─────────────────┐              │
         └──────────────│     Redis       │──────────────┘
                        │   Port 6379     │
                        └─────────────────┘
                               │
                      ┌─────────────────┐
                      │  Celery Worker  │
                      │  + Beat Scheduler│
                      └─────────────────┘
```

## API Endpoints

- `GET /health` - Health check
- `GET /auth/login` - Instagram OAuth login
- `POST /media/upload` - Upload media
- `POST /media/publish` - Publish immediately
- `POST /media/schedule` - Schedule publishing
- `GET /media/published` - Get published posts
- `GET /media/errors` - Get publishing errors
- `POST /media/retry/{job_id}` - Retry failed publish

For complete API documentation, visit http://localhost:8000/docs after starting the services.
