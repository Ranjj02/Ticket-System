"""Pydantic request/response schemas (the API contract)."""
from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
import re

from pydantic import BaseModel, ConfigDict, Field, StrictInt, field_serializer, field_validator

EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


# ---------- Auth ----------
class RegisterIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(max_length=255)
    password: str = Field(min_length=6, max_length=128)

    @field_validator("name")
    @classmethod
    def _strip_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Name is required")
        return v

    @field_validator("email")
    @classmethod
    def _normalise_email(cls, v: str) -> str:
        v = v.strip().lower()
        if not re.match(EMAIL_PATTERN, v):
            raise ValueError("Enter a valid email address")
        return v


class LoginIn(BaseModel):
    email: str
    password: str

    @field_validator("email")
    @classmethod
    def _normalise_email(cls, v: str) -> str:
        return v.strip().lower()


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    is_admin: bool


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---------- Events ----------
class Category(str, Enum):
    concert = "concert"
    conference = "conference"
    sports = "sports"
    theatre = "theatre"
    comedy = "comedy"
    festival = "festival"
    other = "other"


def to_naive_utc(value: datetime) -> datetime:
    """Store everything as naive UTC; naive input is assumed to already be UTC."""
    if value.tzinfo is not None:
        value = value.astimezone(timezone.utc).replace(tzinfo=None)
    return value


def _clean_code(v: str) -> str:
    v = v.strip().upper()
    if not v:
        raise ValueError("Event code is required")
    return v


def _clean_text(v: str) -> str:
    v = v.strip()
    if not v:
        raise ValueError("Must not be blank")
    return v


class EventIn(BaseModel):
    code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=200)
    venue: str = Field(min_length=1, max_length=200)
    category: Category
    starts_at: datetime
    price: float = Field(ge=0)
    seats_available: StrictInt = Field(ge=0)

    _code = field_validator("code")(_clean_code)
    _text = field_validator("name", "venue")(_clean_text)
    _when = field_validator("starts_at")(to_naive_utc)


class EventUpdate(BaseModel):
    code: str | None = Field(default=None, min_length=1, max_length=50)
    name: str | None = Field(default=None, min_length=1, max_length=200)
    venue: str | None = Field(default=None, min_length=1, max_length=200)
    category: Category | None = None
    starts_at: datetime | None = None
    price: float | None = Field(default=None, ge=0)
    seats_available: StrictInt | None = Field(default=None, ge=0)

    _code = field_validator("code")(_clean_code)
    _text = field_validator("name", "venue")(_clean_text)
    _when = field_validator("starts_at")(to_naive_utc)


class EventSearch(BaseModel):
    """Query-string filters for GET /api/events/search. All are optional."""

    q: str | None = None
    name: str | None = None
    venue: str | None = None
    category: Category | None = None
    date_from: datetime | None = None
    date_to: datetime | None = None
    min_price: float | None = Field(default=None, ge=0)
    max_price: float | None = Field(default=None, ge=0)

    @field_validator("date_from", "date_to")
    @classmethod
    def _utc(cls, v: datetime | None) -> datetime | None:
        return to_naive_utc(v) if v else None

    @field_validator("q", "name", "venue")
    @classmethod
    def _blank_is_none(cls, v: str | None) -> str | None:
        return (v.strip() or None) if v is not None else None


class AddSeatsIn(BaseModel):
    seats: StrictInt = Field(ge=1)


class EventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    price: float
    seats_available: int

    @field_serializer("starts_at")
    def _utc(self, v: datetime) -> str:
        return v.replace(tzinfo=timezone.utc).isoformat()


# ---------- Bookings ----------
class BookIn(BaseModel):
    tickets: StrictInt = Field(ge=1, description="Whole number of tickets, at least 1")


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_id: int
    tickets: int
    total_price: float
    booked_at: datetime
    status: str
    can_cancel: bool
    event: EventOut

    @field_serializer("booked_at")
    def _utc(self, v: datetime) -> str:
        return v.replace(tzinfo=timezone.utc).isoformat()
