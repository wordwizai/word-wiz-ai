import logging
import os
import secrets
from datetime import timedelta

from authlib.integrations.starlette_client import OAuth, OAuthError
from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from auth.auth_handler import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    create_access_token,
    create_user,
    get_user,
)
from crud.guest_users import parse_guest_id, upgrade_guest_user
from database import get_db
from models import User

logger = logging.getLogger(__name__)

router = APIRouter()

# Load these from env for security
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")

oauth = OAuth()
oauth.register(
    name="google",
    client_id=GOOGLE_CLIENT_ID,
    client_secret=GOOGLE_CLIENT_SECRET,
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_kwargs={"scope": "openid email profile"},
)


# How many usernames to try before giving up on a new account. Each retry adds
# a random suffix, so a second collision is already very unlikely.
USERNAME_ATTEMPTS = 5


def _create_google_user(
    db: Session, guest_id: str | None, email: str, full_name: str | None
) -> User:
    """Create the account for a first Google sign-in.

    Usernames are unique, and the email prefix alone isn't: jane@gmail.com and
    jane@school.org both want "jane". Nobody signs in with it, so a taken one
    just gets a random suffix.
    """
    base = email.split("@")[0]
    username = base
    for _ in range(USERNAME_ATTEMPTS):
        if not db.query(User.id).filter(User.username == username).first():
            try:
                user = upgrade_guest_user(
                    db,
                    guest_id,
                    username=username,
                    email=email,
                    full_name=full_name,
                    hashed_password=None,
                )
                if user is None:
                    user = create_user(
                        db,
                        User(
                            email=email,
                            full_name=full_name,
                            username=username,
                            hashed_password=None,  # Google accounts have none
                        ),
                    )
                return user
            except IntegrityError:
                # Lost a race: either the same person's other tab made this
                # account, or someone else just took the username.
                db.rollback()
                existing = get_user(db, email)
                if existing is not None:
                    return existing
        username = f"{base}-{secrets.token_hex(3)}"
    raise RuntimeError("Could not find a free username for a new Google account")


def _back_to_signup(reason: str) -> RedirectResponse:
    """Send someone whose Google sign-in didn't finish back to the signup page,
    which explains `reason` ("cancelled" or "failed"). This route is opened in
    the browser, so an error response here is a bare page with no way back."""
    return RedirectResponse(url=f"{os.getenv('FRONTEND_URL')}/signup?google={reason}")


@router.get("/login")
async def login_with_google(request: Request, guest_id: str | None = None):
    # Held in the session cookie until Google sends the visitor back, so a
    # new Google account can take over the browser's try-mode guest row.
    if parse_guest_id(guest_id):
        request.session["guest_id"] = guest_id
    else:
        request.session.pop("guest_id", None)
    redirect_uri = request.url_for("google_auth_callback")
    return await oauth.google.authorize_redirect(
        request, redirect_uri, prompt="select_account"
    )


@router.get("/callback", name="google_auth_callback")
async def google_auth_callback(request: Request, db: Session = Depends(get_db)):
    try:
        token = await oauth.google.authorize_access_token(request)
    except OAuthError as error:
        # access_denied is the visitor pressing Cancel. Anything else is
        # usually a lost or expired session cookie.
        logger.warning("Google sign-in did not finish: %s", error.error)
        return _back_to_signup(
            "cancelled" if error.error == "access_denied" else "failed"
        )

    # Example user_info fields: email, name, picture
    user_info = token.get("userinfo")
    if not user_info or not user_info.get("email_verified"):
        logger.warning("Google sign-in returned no verified email")
        return _back_to_signup("failed")

    email = user_info.get("email")

    # Check your database: If user exists, log them in; if not, create a new one
    db_user = get_user(db, email)
    guest_id = request.session.pop("guest_id", None)
    if db_user is None:
        db_user = _create_google_user(db, guest_id, email, user_info.get("name"))

    # Generate a session or JWT for the frontend
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    jwt_token = create_access_token(
        data={"sub": db_user.email}, expires_delta=access_token_expires
    )

    frontend_url = os.getenv("FRONTEND_URL")

    # Send the token back to the frontend (e.g., in a redirect or JSON)
    response = RedirectResponse(url=f"{frontend_url}/oauth-callback?token={jwt_token}")
    return response
