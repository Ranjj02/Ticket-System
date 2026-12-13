"""Application settings, read from environment variables with safe local defaults."""
from __future__ import annotations

import os
from dataclasses import dataclass, field


def _parse_emails(raw: str) -> frozenset[str]:
    return frozenset(e.strip().lower() for e in raw.split(",") if e.strip())


@dataclass(frozen=True)
class Settings:
    """All tunables in one immutable object so tests can build their own."""

    database_url: str = "sqlite:///./event_booking.db"
    secret_key: str = "dev-secret-change-me-in-production-please"
    token_expire_minutes: int = 60 * 24
    # Users who register with one of these emails are made admins.
    admin_emails: frozenset[str] = field(default_factory=frozenset)
    cors_origins: tuple[str, ...] = ("http://localhost:5173",)

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            database_url=os.getenv("DATABASE_URL", cls.database_url),
            secret_key=os.getenv("SECRET_KEY", cls.secret_key),
            token_expire_minutes=int(os.getenv("TOKEN_EXPIRE_MINUTES", cls.token_expire_minutes)),
            admin_emails=_parse_emails(os.getenv("ADMIN_EMAILS", "admin@example.com")),
            cors_origins=tuple(
                o.strip()
                for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
                if o.strip()
            ),
        )
