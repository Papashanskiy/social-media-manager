import uuid
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from authlib.integrations.starlette_client import OAuth
from authlib.integrations.starlette_client import OAuthError
from app.core.database import get_db
from app.core.config import settings
from app.models.user import User
from app.models.media import ActivityLog
from app.core.security import create_access_token, get_current_user
import httpx

router = APIRouter()

# OAuth configuration
oauth = OAuth()
oauth.register(
    name="instagram",
    client_id=settings.instagram_client_id,
    client_secret=settings.instagram_client_secret,
    server_metadata_url="https://graph.instagram.com/.well-known/oauth_authorization_server/",
    client_kwargs={"scope": "user_profile,user_media"},
)


@router.get("/login")
async def login(request: Request):
    """Redirect to Instagram OAuth login"""
    if not settings.instagram_client_id or not settings.instagram_client_secret:
        raise HTTPException(
            status_code=500, detail="Instagram API credentials not configured"
        )

    redirect_uri = settings.instagram_redirect_uri
    return await oauth.instagram.authorize_redirect(request, redirect_uri)


@router.get("/callback")
async def auth_callback(request: Request, db: Session = Depends(get_db)):
    """Handle Instagram OAuth callback"""
    try:
        token = await oauth.instagram.authorize_access_token(request)
    except OAuthError as error:
        raise HTTPException(status_code=400, detail=f"OAuth error: {error.description}")

    # Get user info from Instagram
    async with httpx.AsyncClient() as client:
        user_response = await client.get(
            "https://graph.instagram.com/me",
            params={
                "fields": "id,username,account_type",
                "access_token": token["access_token"],
            },
        )

        if user_response.status_code != 200:
            raise HTTPException(
                status_code=400, detail="Failed to fetch user info from Instagram"
            )

        user_data = user_response.json()

    # Check if user exists, create or update
    user = db.query(User).filter(User.id == user_data["id"]).first()

    if user:
        # Update existing user
        user.username = user_data["username"]
        user.access_token = token["access_token"]
        user.token_expires_at = datetime.utcnow() + timedelta(
            seconds=token.get("expires_in", 3600)
        )
        user.updated_at = datetime.utcnow()
    else:
        # Create new user
        user = User(
            id=user_data["id"],
            username=user_data["username"],
            access_token=token["access_token"],
            token_expires_at=datetime.utcnow()
            + timedelta(seconds=token.get("expires_in", 3600)),
        )
        db.add(user)

    # Log activity
    activity = ActivityLog(
        id=str(uuid.uuid4()),
        user_id=user.id,
        action="login",
        description=f"User {user.username} logged in via Instagram OAuth",
    )
    db.add(activity)

    db.commit()

    # Create access token for our app
    access_token = create_access_token(data={"sub": user.id})

    # Redirect to frontend with token
    frontend_url = f"http://localhost:3000/dashboard?token={access_token}"
    return RedirectResponse(url=frontend_url)


@router.get("/me")
async def get_current_user(current_user: User = Depends(get_current_user)):
    """Get current user info"""
    return {
        "id": current_user.id,
        "username": current_user.username,
        "full_name": current_user.full_name,
        "profile_picture_url": current_user.profile_picture_url,
    }


# TODO: Add get_current_user dependency function
