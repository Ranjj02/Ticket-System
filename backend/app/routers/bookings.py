"""Booking endpoints: POST /api/events/:id/book and /api/bookings/*."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import User
from ..schemas import BookIn, BookingOut
from ..services.booking_service import BookingService

router = APIRouter(prefix="/api", tags=["bookings"])


def _service(db: Session = Depends(get_db)) -> BookingService:
    return BookingService(db)


@router.post("/events/{event_id}/book", response_model=BookingOut, status_code=201)
def book_event(
    event_id: int,
    body: BookIn,
    user: User = Depends(get_current_user),
    service: BookingService = Depends(_service),
):
    return service.book(user, event_id, body.tickets)


@router.get("/bookings/me", response_model=list[BookingOut])
def my_bookings(user: User = Depends(get_current_user), service: BookingService = Depends(_service)):
    return service.list_for_user(user)


@router.post("/bookings/{booking_id}/cancel", response_model=BookingOut)
def cancel_booking(
    booking_id: int,
    user: User = Depends(get_current_user),
    service: BookingService = Depends(_service),
):
    return service.cancel(user, booking_id)
