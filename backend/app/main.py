from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.core.config import settings
from app.core.database import engine, Base
from app.api.routes import auth, media, health

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Social Media Manager",
    description="Content publishing service with Instagram integration",
    version="1.0.0",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount uploads directory for static file serving
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["authentication"])
app.include_router(media.router, prefix="/media", tags=["media"])
app.include_router(health.router, tags=["health"])


@app.get("/")
async def root():
    return {"message": "Social Media Manager API", "version": "1.0.0"}
