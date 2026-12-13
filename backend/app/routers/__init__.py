"""Router registration lives here so main.py stays small."""
from fastapi import FastAPI

from . import auth


def register_routers(app: FastAPI) -> None:
    app.include_router(auth.router)
