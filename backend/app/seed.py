"""Seed the database with a demo admin, a demo user and sample events.

Run with:  python -m app.seed
Safe to run more than once: existing users/events (by email/code) are skipped.
"""
from __future__ import annotations

from datetime import timedelta

from sqlalchemy import select

from .config import Settings
from .database import Base, build_engine, build_session_factory
from .models import Event, User, utcnow
from .security import hash_password

DEMO_USERS = [
    ("Admin", "admin@example.com", "admin123", True),
    ("Demo User", "user@example.com", "user123", False),
]

# (code, name, venue, category, days from now, hour, price, seats)
DEMO_EVENTS = [
    ("ROCK-2027", "Neon Nights Rock Festival", "Jawaharlal Nehru Stadium, Delhi", "concert", 12, 18, 1499.0, 250),
    ("JAZZ-0101", "Midnight Jazz Sessions", "Blue Frog, Mumbai", "concert", 5, 21, 799.0, 60),
    ("PYCON-IN", "PyCon India", "Bangalore International Exhibition Centre", "conference", 40, 9, 2500.0, 500),
    ("DEVSUMMIT", "Frontend Dev Summit", "HICC, Hyderabad", "conference", 25, 10, 1800.0, 300),
    ("IPL-FINAL", "T20 League Final", "Wankhede Stadium, Mumbai", "sports", 30, 19, 3500.0, 1000),
    ("ISL-DERBY", "Kolkata Football Derby", "Salt Lake Stadium, Kolkata", "sports", 9, 19, 450.0, 2),
    ("HAMLET-26", "Hamlet", "Prithvi Theatre, Mumbai", "theatre", 3, 19, 600.0, 0),
    ("STANDUP-1", "Open Mic Comedy Night", "Canvas Laugh Club, Noida", "comedy", 7, 20, 399.0, 80),
    ("SUNBURN", "Sunburn Beach Festival", "Vagator, Goa", "festival", 60, 16, 4999.0, 1500),
]


def seed(settings: Settings | None = None) -> None:
    settings = settings or Settings.from_env()
    engine = build_engine(settings.database_url)
    Base.metadata.create_all(engine)
    session_factory = build_session_factory(engine)

    with session_factory() as db:
        for name, email, password, is_admin in DEMO_USERS:
            if not db.scalar(select(User).where(User.email == email)):
                db.add(User(name=name, email=email, password_hash=hash_password(password), is_admin=is_admin))

        today = utcnow().replace(minute=0, second=0, microsecond=0)
        for code, name, venue, category, days, hour, price, seats in DEMO_EVENTS:
            if not db.scalar(select(Event).where(Event.code == code)):
                # Hours above are IST; convert to the UTC we store.
                starts = (today + timedelta(days=days)).replace(hour=hour) - timedelta(hours=5, minutes=30)
                db.add(Event(code=code, name=name, venue=venue, category=category,
                             starts_at=starts, price=price, seats_available=seats))
        db.commit()
    engine.dispose()
    print("Seeded. Admin: admin@example.com / admin123 · User: user@example.com / user123")


if __name__ == "__main__":  # pragma: no cover
    seed()
