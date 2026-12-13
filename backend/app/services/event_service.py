"""Event management rules: unique codes, upcoming listing, seat top-ups."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..errors import ConflictError, NotFoundError
from ..models import Event, utcnow
from ..schemas import EventIn, EventUpdate


class EventService:
    def __init__(self, db: Session):
        self.db = db

    def get(self, event_id: int) -> Event:
        event = self.db.get(Event, event_id)
        if event is None:
            raise NotFoundError(f"Event {event_id} not found")
        return event

    def list_upcoming(self) -> list[Event]:
        stmt = select(Event).where(Event.starts_at > utcnow()).order_by(Event.starts_at, Event.id)
        return list(self.db.scalars(stmt))

    def create(self, data: EventIn) -> Event:
        self._ensure_code_is_free(data.code)
        event = Event(**data.model_dump(mode="python"))
        event.category = data.category.value
        self.db.add(event)
        self.db.commit()
        return event

    def update(self, event_id: int, data: EventUpdate) -> Event:
        event = self.get(event_id)
        changes = data.model_dump(exclude_unset=True, exclude_none=True)
        if "code" in changes and changes["code"] != event.code:
            self._ensure_code_is_free(changes["code"])
        if "category" in changes:
            changes["category"] = changes["category"].value
        for field, value in changes.items():
            setattr(event, field, value)
        self.db.commit()
        return event

    def delete(self, event_id: int) -> None:
        self.db.delete(self.get(event_id))
        self.db.commit()

    def add_seats(self, event_id: int, seats: int) -> Event:
        event = self.get(event_id)
        event.seats_available += seats
        self.db.commit()
        return event

    def _ensure_code_is_free(self, code: str) -> None:
        if self.db.scalar(select(Event.id).where(Event.code == code)) is not None:
            raise ConflictError(f"An event with code '{code}' already exists")
