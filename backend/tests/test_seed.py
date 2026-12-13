from sqlalchemy import func, select

from app.config import Settings
from app.database import build_engine, build_session_factory
from app.models import Event, User
from app.seed import DEMO_EVENTS, DEMO_USERS, seed


def test_seed_is_idempotent(tmp_path):
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'seed.db'}")
    seed(settings)
    seed(settings)

    engine = build_engine(settings.database_url)
    with build_session_factory(engine)() as db:
        assert db.scalar(select(func.count(User.id))) == len(DEMO_USERS)
        assert db.scalar(select(func.count(Event.id))) == len(DEMO_EVENTS)
        assert db.scalar(select(User).where(User.email == "admin@example.com")).is_admin
    engine.dispose()
