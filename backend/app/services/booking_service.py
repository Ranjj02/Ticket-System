"""Booking rules: valid ticket counts, no overselling, no booking started events."""
from __future__ import annotations

from sqlalchemy import select, update
from sqlalchemy.orm import Session, joinedload

from ..errors import BadRequestError, NotFoundError
from ..models import Booking, BookingStatus, Event, User, utcnow


class BookingService:
    def __init__(self, db: Session):
        self.db = db

    def book(self, user: User, event_id: int, tickets: int) -> Booking:
        if isinstance(tickets, bool) or not isinstance(tickets, int) or tickets < 1:
            raise BadRequestError("Tickets must be a whole number of at least 1")

        event = self.db.get(Event, event_id)
        if event is None:
            raise NotFoundError(f"Event {event_id} not found")
        if event.has_started():
            raise BadRequestError("This event has already started and can no longer be booked")

        # Conditional decrement: only succeeds if enough seats remain at write time,
        # so two concurrent bookings can never take the same seats.
        result = self.db.execute(
            update(Event)
            .where(Event.id == event_id, Event.seats_available >= tickets)
            .values(seats_available=Event.seats_available - tickets)
        )
        if result.rowcount == 0:
            self.db.rollback()
            self.db.refresh(event)
            raise BadRequestError(
                f"Cannot book {tickets} ticket(s): only {event.seats_available} seat(s) available"
            )

        booking = Booking(
            user_id=user.id,
            event_id=event.id,
            tickets=tickets,
            total_price=round(event.price * tickets, 2),
            status=BookingStatus.CONFIRMED.value,
        )
        self.db.add(booking)
        self.db.commit()
        self.db.refresh(event)
        return booking

    def list_for_user(self, user: User) -> list[Booking]:
        stmt = (
            select(Booking)
            .options(joinedload(Booking.event))
            .where(Booking.user_id == user.id)
            .order_by(Booking.booked_at.desc(), Booking.id.desc())
        )
        return list(self.db.scalars(stmt))
