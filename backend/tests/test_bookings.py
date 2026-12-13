"""Booking tickets and listing my bookings."""
from datetime import datetime, timedelta, timezone

import pytest

from app.models import Event
from tests.conftest import past


def seats_of(client, headers, event_id):
    return next(e for e in client.get("/api/events", headers=headers).json() if e["id"] == event_id)[
        "seats_available"
    ]


class TestBook:
    def test_booking_decreases_seats_and_returns_record(self, client, user_headers, create_event):
        ev = create_event(seats_available=10, price=25.5)
        res = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 3}, headers=user_headers)
        assert res.status_code == 201, res.text
        body = res.json()
        assert body["tickets"] == 3
        assert body["total_price"] == 76.5
        assert body["status"] == "confirmed"
        assert body["event"]["id"] == ev["id"]
        assert body["booked_at"]
        assert seats_of(client, user_headers, ev["id"]) == 7

    def test_can_book_exactly_all_remaining_seats(self, client, user_headers, create_event):
        ev = create_event(seats_available=4)
        res = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 4}, headers=user_headers)
        assert res.status_code == 201
        assert seats_of(client, user_headers, ev["id"]) == 0

    @pytest.mark.parametrize("bad", [0, -1, 1.5, "2", None, True])
    def test_invalid_ticket_counts_are_rejected_and_seats_unchanged(
        self, client, user_headers, create_event, bad
    ):
        ev = create_event(seats_available=10)
        res = client.post(f"/api/events/{ev['id']}/book", json={"tickets": bad}, headers=user_headers)
        assert res.status_code in (400, 422)
        assert "tickets" in res.json()["detail"].lower()
        assert seats_of(client, user_headers, ev["id"]) == 10

    def test_more_tickets_than_seats_is_rejected_and_seats_unchanged(
        self, client, user_headers, create_event
    ):
        ev = create_event(seats_available=5)
        res = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 6}, headers=user_headers)
        assert res.status_code == 400
        assert "5" in res.json()["detail"]
        assert seats_of(client, user_headers, ev["id"]) == 5

    def test_sold_out_event_cannot_be_booked(self, client, user_headers, create_event):
        ev = create_event(seats_available=0)
        res = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 1}, headers=user_headers)
        assert res.status_code == 400

    def test_past_event_cannot_be_booked(self, client, user_headers, create_event):
        ev = create_event(starts_at=past(1), seats_available=10)
        res = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 1}, headers=user_headers)
        assert res.status_code == 400
        assert "already started" in res.json()["detail"]

    def test_booking_missing_event_returns_404(self, client, user_headers):
        assert client.post("/api/events/999/book", json={"tickets": 1}, headers=user_headers).status_code == 404

    def test_booking_requires_authentication(self, client, create_event):
        ev = create_event()
        assert client.post(f"/api/events/{ev['id']}/book", json={"tickets": 1}).status_code == 401

    def test_total_uses_price_at_time_of_booking(self, client, user_headers, admin_headers, create_event):
        ev = create_event(price=10)
        client.post(f"/api/events/{ev['id']}/book", json={"tickets": 2}, headers=user_headers)
        client.put(f"/api/events/{ev['id']}", json={"price": 99}, headers=admin_headers)
        mine = client.get("/api/bookings/me", headers=user_headers).json()
        assert mine[0]["total_price"] == 20


class TestMyBookings:
    def test_lists_only_my_bookings_newest_first(self, client, register, create_event):
        alice = register(email="alice@test.com")["headers"]
        bob = register(email="bob@test.com")["headers"]
        ev = create_event(seats_available=20)
        client.post(f"/api/events/{ev['id']}/book", json={"tickets": 1}, headers=alice)
        client.post(f"/api/events/{ev['id']}/book", json={"tickets": 2}, headers=bob)
        client.post(f"/api/events/{ev['id']}/book", json={"tickets": 3}, headers=alice)

        res = client.get("/api/bookings/me", headers=alice)
        assert res.status_code == 200
        assert [b["tickets"] for b in res.json()] == [3, 1]

    def test_my_bookings_include_event_details_and_cancellable_flag(
        self, client, user_headers, create_event
    ):
        ev = create_event(name="Jazz Night")
        client.post(f"/api/events/{ev['id']}/book", json={"tickets": 1}, headers=user_headers)
        booking = client.get("/api/bookings/me", headers=user_headers).json()[0]
        assert booking["event"]["name"] == "Jazz Night"
        assert booking["can_cancel"] is True

    def test_my_bookings_requires_auth(self, client):
        assert client.get("/api/bookings/me").status_code == 401


def test_booking_cannot_oversell_when_seats_change_underneath(app, client, user_headers, create_event):
    """The seat decrement is a conditional UPDATE, so a stale read can't oversell."""
    ev = create_event(seats_available=3)
    # Simulate another buyer taking seats directly in the database.
    with app.state.session_factory() as s:
        s.get(Event, ev["id"]).seats_available = 1
        s.commit()
    res = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 2}, headers=user_headers)
    assert res.status_code == 400
    assert seats_of(client, user_headers, ev["id"]) == 1


def test_event_starting_now_counts_as_started(app, client, user_headers, create_event):
    ev = create_event()
    with app.state.session_factory() as s:
        s.get(Event, ev["id"]).starts_at = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(seconds=1)
        s.commit()
    res = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 1}, headers=user_headers)
    assert res.status_code == 400
