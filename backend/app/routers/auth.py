"""/api/auth endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..config import Settings
from ..database import get_db
from ..deps import get_current_user, get_settings
from ..models import User
from ..schemas import LoginIn, RegisterIn, TokenOut, UserOut
from ..services.auth_service import AuthService

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _service(db: Session = Depends(get_db), settings: Settings = Depends(get_settings)) -> AuthService:
    return AuthService(db, settings)


@router.post("/register", response_model=TokenOut, status_code=201)
def register(body: RegisterIn, service: AuthService = Depends(_service)):
    user = service.register(body.name, body.email, body.password)
    return TokenOut(access_token=service.issue_token(user), user=UserOut.model_validate(user))


@router.post("/login", response_model=TokenOut)
def login(body: LoginIn, service: AuthService = Depends(_service)):
    user = service.authenticate(body.email, body.password)
    return TokenOut(access_token=service.issue_token(user), user=UserOut.model_validate(user))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user
