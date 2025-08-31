# SocialPulse - Content Publishing Service

A comprehensive fullstack application for managing and scheduling Instagram content with automated media processing and publishing capabilities.

## Features

- 📱 **Instagram OAuth Integration** - Secure login with Instagram credentials
- 📤 **Media Upload & Processing** - Automatic optimization for Instagram compatibility
- ⏰ **Content Scheduling** - Schedule posts for future publishing
- 📊 **Dashboard Analytics** - Track published posts, errors, and activity
- 🔄 **Error Handling & Retry** - Robust error handling with retry capabilities
- 🎨 **Modern Dark UI** - Beautiful dark theme with teal accent colors

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **PostgreSQL** - Primary database
- **Redis** - Celery broker for background tasks
- **Celery** - Distributed task queue for scheduling
- **SQLAlchemy** - ORM with Alembic migrations
- **Authlib** - OAuth2 authentication

### Frontend
- **React** - UI framework with Vite
- **React Query** - Data fetching and caching
- **React Router** - Client-side routing
- **Lucide React** - Modern icon library
- **React Hot Toast** - Notification system

### Media Processing
- **FFmpeg** - Video/image processing service
- **Docker** - Containerized microservice architecture

## Quick Start

### Prerequisites
- Docker and Docker Compose
- Instagram Developer Account
- Git

### 1. Clone and Setup

```bash
git clone <repository-url>
cd social-media-manager
cp .env.example .env
```

### 2. Instagram API Setup

1. Go to [Facebook Developers](https://developers.facebook.com/)
2. Create a new app and add Instagram Basic Display
3. Get your Client ID and Client Secret
4. Add redirect URI: `http://localhost:8000/auth/callback`

### 3. Configure Environment

Edit `.env` file with your Instagram credentials:

```env
INSTAGRAM_CLIENT_ID=your_instagram_client_id
INSTAGRAM_CLIENT_SECRET=your_instagram_client_secret
SECRET_KEY=your_secret_key_here
```

Generate a secure secret key:
```bash
openssl rand -hex 32
```

### 4. Launch Application

```bash
docker-compose up --build
```

The application will be available at:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## Architecture

### Services

1. **Backend (FastAPI)** - Main API server
2. **Frontend (React)** - Web interface
3. **PostgreSQL** - Database
4. **Redis** - Message broker
5. **Celery Worker** - Background task processor
6. **Celery Beat** - Task scheduler
7. **FFmpeg Service** - Media processing

### API Endpoints

- `GET /health` - Health check
- `GET /auth/login` - Instagram OAuth login
- `GET /auth/callback` - OAuth callback
- `GET /auth/me` - Current user info
- `POST /media/upload` - Upload media
- `GET /media/preview/{id}` - Media preview
- `POST /media/publish` - Publish immediately
- `POST /media/schedule` - Schedule publishing
- `GET /media/published` - Published posts
- `GET /media/errors` - Publishing errors
- `GET /media/activities` - Activity log
- `POST /media/retry/{job_id}` - Retry failed publish

### Database Schema

- **Users** - User accounts and Instagram tokens
- **Media** - Uploaded media metadata
- **PublishJobs** - Publishing tasks and scheduling
- **ErrorLogs** - Error tracking
- **ActivityLogs** - User activity timeline

## Development

### Backend Development

```bash
cd backend
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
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
alembic revision --autogenerate -m "Description"
alembic upgrade head
```

### Running Tests

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

### Code Quality

```bash
# Backend linting
cd backend
black app tests
flake8 app

# Frontend linting
cd frontend
npm run lint
```

## Media Processing

The FFmpeg service automatically processes uploaded media:

### Images
- Converts to JPEG format
- Resizes to max 1080px width
- Optimizes for Instagram requirements

### Videos
- Converts to MP4 (H.264 + AAC)
- Scales to max 720p resolution
- Limits to 30fps maximum
- Optimizes encoding for Instagram

## Deployment

### Production Environment Variables

```env
DATABASE_URL=postgresql://user:password@host:port/dbname
REDIS_URL=redis://host:port/db
INSTAGRAM_CLIENT_ID=production_client_id
INSTAGRAM_CLIENT_SECRET=production_client_secret
SECRET_KEY=production_secret_key
```

### Docker Production Build

```bash
docker-compose -f docker-compose.prod.yml up --build
```

## Security Features

- OAuth2 authentication with Instagram
- JWT token-based API authentication
- Automatic token refresh handling
- Input validation and sanitization
- File type and size restrictions
- CORS protection

## Monitoring

- Health check endpoint: `/health`
- Comprehensive error logging
- Activity tracking
- Publishing success/failure metrics

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Check the GitHub Issues
- Review the API documentation at `/docs`
- Consult the error logs in the dashboard