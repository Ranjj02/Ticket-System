"""Cancelling bookings: owner only, before the event starts, never twice."""
from datetime import timedelta

from app.models import Event, utcnow


def book(client, headers, event_id, tickets=2):
    res = client.post(f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=headers)
    assert res.status_code == 201, res.text
    return res.json()


def seats_of(client, headers, event_id):
    return next(e for e in client.get("/api/events", headers=headers).json() if e["id"] == event_id)[
        "seats_available"
    ]


def test_owner_can_cancel_and_seats_are_returned(client, user_headers, create_event):
    ev = create_event(seats_available=10)
    booking = book(client, user_headers, ev["id"], tickets=4)
    assert seats_of(client, user_headers, ev["id"]) == 6

    res = client.post(f"/api/bookings/{booking['id']}/cancel", headers=user_headers)
    assert res.status_code == 200
    assert res.json()["status"] == "cancelled"
    assert res.json()["can_cancel"] is False
    assert seats_of(client, user_headers, ev["id"]) == 10


def test_cannot_cancel_twice(client, user_headers, create_event):
    ev = create_event(seats_available=10)
    booking = book(client, user_headers, ev["id"], tickets=4)
    client.post(f"/api/bookings/{booking['id']}/cancel", headers=user_headers)

    res = client.post(f"/api/bookings/{booking['id']}/cancel", headers=user_headers)
    assert res.status_code == 409
    assert "already cancelled" in res.json()["detail"]
    assert seats_of(client, user_headers, ev["id"]) == 10


def test_other_user_cannot_cancel(client, register, create_event):
    owner = register(email="owner@test.com")["headers"]
    intruder = register(email="intruder@test.com")["headers"]
    ev = create_event(seats_available=10)
    booking = book(client, owner, ev["id"])

    res = client.post(f"/api/bookings/{booking['id']}/cancel", headers=intruder)
    assert res.status_code == 403
    assert seats_of(client, owner, ev["id"]) == 8


def test_admin_cannot_cancel_someone_elses_booking(client, user_headers, admin_headers, create_event):
    ev = create_event(seats_available=10)
    booking = book(client, user_headers, ev["id"])
    assert client.post(f"/api/bookings/{booking['id']}/cancel", headers=admin_headers).status_code == 403


def test_cannot_cancel_after_event_started(app, client, user_headers, create_event):
    ev = create_event(seats_available=10)
    booking = book(client, user_headers, ev["id"])
    with app.state.session_factory() as s:
        s.get(Event, ev["id"]).starts_at = utcnow() - timedelta(minutes=5)
        s.commit()

    res = client.post(f"/api/bookings/{booking['id']}/cancel", headers=user_headers)
    assert res.status_code == 400
    assert "started" in res.json()["detail"]
    mine = client.get("/api/bookings/me", headers=user_headers).json()[0]
    assert mine["status"] == "confirmed"
    assert mine["can_cancel"] is False


def test_cancel_missing_booking_returns_404(client, user_headers):
    assert client.post("/api/bookings/999/cancel", headers=user_headers).status_code == 404


def test_cancel_requires_auth(client):
    assert client.post("/api/bookings/1/cancel").status_code == 401



def test_stale_double_cancel_does_not_return_seats_twice(app, client, user_headers, create_event):
    """Two requests that both loaded the booking before either one cancelled it."""
    import pytest

    from app.errors import ConflictError
    from app.models import Booking
    from app.services.booking_service import BookingService

    ev = create_event(seats_available=10)
    booking_id = book(client, user_headers, ev["id"], tickets=4)["id"]

    with app.state.session_factory() as first, app.state.session_factory() as second:
        stale = second.get(Booking, booking_id)  # 'second' now holds a confirmed copy
        owner = stale.user
        _ = stale.event

        BookingService(first).cancel(first.get(Booking, booking_id).user, booking_id)
        with pytest.raises(ConflictError):
            BookingService(second).cancel(owner, booking_id)

    assert seats_of(client, user_headers, ev["id"]) == 10
