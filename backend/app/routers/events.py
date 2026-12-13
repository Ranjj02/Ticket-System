"""/api/events endpoints. Reads need a logged-in user; writes need an admin."""
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user, require_admin
from ..schemas import AddSeatsIn, EventIn, EventOut, EventSearch, EventUpdate
from ..services.event_service import EventService

router = APIRouter(prefix="/api/events", tags=["events"])


def _service(db: Session = Depends(get_db)) -> EventService:
    return EventService(db)


@router.get("", response_model=list[EventOut], dependencies=[Depends(get_current_user)])
def list_events(service: EventService = Depends(_service)):
    return service.list_upcoming()


@router.get("/search", response_model=list[EventOut], dependencies=[Depends(get_current_user)])
def search_events(filters: Annotated[EventSearch, Query()], service: EventService = Depends(_service)):
    return service.search(filters)


@router.post("", response_model=EventOut, status_code=201, dependencies=[Depends(require_admin)])
def create_event(body: EventIn, service: EventService = Depends(_service)):
    return service.create(body)


@router.put("/{event_id}", response_model=EventOut, dependencies=[Depends(require_admin)])
def update_event(event_id: int, body: EventUpdate, service: EventService = Depends(_service)):
    return service.update(event_id, body)


@router.delete("/{event_id}", status_code=204, dependencies=[Depends(require_admin)])
def delete_event(event_id: int, service: EventService = Depends(_service)):
    service.delete(event_id)
    return Response(status_code=204)


@router.post("/{event_id}/add-seats", response_model=EventOut, dependencies=[Depends(require_admin)])
def add_seats(event_id: int, body: AddSeatsIn, service: EventService = Depends(_service)):
    return service.add_seats(event_id, body.seats)
