"""Event management rules: unique codes, upcoming listing, seat top-ups."""
from __future__ import annotations

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from ..errors import BadRequestError, ConflictError, NotFoundError
from ..models import Event, utcnow
from ..schemas import EventIn, EventSearch, EventUpdate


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

    def search(self, f: EventSearch) -> list[Event]:
        """Upcoming events matching every filter that was supplied."""
        if f.min_price is not None and f.max_price is not None and f.min_price > f.max_price:
            raise BadRequestError("min_price cannot be greater than max_price")
        if f.date_from and f.date_to and f.date_from > f.date_to:
            raise BadRequestError("date_from cannot be after date_to")

        stmt = select(Event).where(Event.starts_at > utcnow())
        if f.q:
            like = f"%{f.q}%"
            stmt = stmt.where(or_(Event.name.ilike(like), Event.venue.ilike(like), Event.code.ilike(like)))
        if f.name:
            stmt = stmt.where(Event.name.ilike(f"%{f.name}%"))
        if f.venue:
            stmt = stmt.where(Event.venue.ilike(f"%{f.venue}%"))
        if f.category:
            stmt = stmt.where(Event.category == f.category.value)
        if f.date_from:
            stmt = stmt.where(Event.starts_at >= f.date_from)
        if f.date_to:
            stmt = stmt.where(Event.starts_at <= f.date_to)
        if f.min_price is not None:
            stmt = stmt.where(Event.price >= f.min_price)
        if f.max_price is not None:
            stmt = stmt.where(Event.price <= f.max_price)
        return list(self.db.scalars(stmt.order_by(Event.starts_at, Event.id)))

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
