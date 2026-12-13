"""Registration and login rules."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import Settings
from ..errors import ConflictError, UnauthorizedError
from ..models import User
from ..security import create_access_token, hash_password, verify_password


class AuthService:
    def __init__(self, db: Session, settings: Settings):
        self.db = db
        self.settings = settings

    def register(self, name: str, email: str, password: str) -> User:
        if self.db.scalar(select(User).where(User.email == email)):
            raise ConflictError("This email is already registered")
        user = User(
            name=name,
            email=email,
            password_hash=hash_password(password),
            is_admin=email in self.settings.admin_emails,
        )
        self.db.add(user)
        self.db.commit()
        return user

    def authenticate(self, email: str, password: str) -> User:
        user = self.db.scalar(select(User).where(User.email == email))
        if not user or not verify_password(password, user.password_hash):
            # Same message for both cases so we don't reveal which emails exist.
            raise UnauthorizedError("Invalid email or password")
        return user

    def issue_token(self, user: User) -> str:
        return create_access_token(user.id, self.settings.secret_key, self.settings.token_expire_minutes)
