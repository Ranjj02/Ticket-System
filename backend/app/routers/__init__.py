"""Router registration lives here so main.py stays small."""
from fastapi import FastAPI

from . import auth, bookings, events


def register_routers(app: FastAPI) -> None:
    app.include_router(auth.router)
    app.include_router(events.router)
    app.include_router(bookings.router)
