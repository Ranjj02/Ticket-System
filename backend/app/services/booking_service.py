"""Booking rules: valid ticket counts, no overselling, no booking started events."""
from __future__ import annotations

from sqlalchemy import select, update
from sqlalchemy.orm import Session, joinedload

from ..errors import BadRequestError, ConflictError, ForbiddenError, NotFoundError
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

    def cancel(self, user: User, booking_id: int) -> Booking:
        booking = self.db.get(Booking, booking_id)
        if booking is None:
            raise NotFoundError(f"Booking {booking_id} not found")
        if booking.user_id != user.id:
            raise ForbiddenError("You can only cancel your own bookings")
        if booking.status == BookingStatus.CANCELLED.value:
            raise ConflictError("This booking is already cancelled")
        if booking.event.has_started():
            raise BadRequestError("This event has already started; the booking can no longer be cancelled")

        # Flip the status only if it is still confirmed, so two simultaneous
        # cancel requests can't both return the seats.
        flipped = self.db.execute(
            update(Booking)
            .where(Booking.id == booking.id, Booking.status == BookingStatus.CONFIRMED.value)
            .values(status=BookingStatus.CANCELLED.value, cancelled_at=utcnow())
        )
        if flipped.rowcount == 0:
            self.db.rollback()
            raise ConflictError("This booking is already cancelled")
        self.db.execute(
            update(Event)
            .where(Event.id == booking.event_id)
            .values(seats_available=Event.seats_available + booking.tickets)
        )
        self.db.commit()
        self.db.refresh(booking)
        return booking
