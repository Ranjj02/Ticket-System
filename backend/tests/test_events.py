"""Events: admin CRUD, listing upcoming events, unique event codes, add-seats."""
from tests.conftest import event_payload, future, past


class TestCreateEvent:
    def test_admin_can_create_event(self, client, admin_headers):
        res = client.post("/api/events", json=event_payload(), headers=admin_headers)
        assert res.status_code == 201
        body = res.json()
        assert body["id"] > 0
        assert body["code"] == "CONC-001"
        assert body["name"] == "Summer Rock Night"
        assert body["venue"] == "City Arena"
        assert body["category"] == "concert"
        assert body["price"] == 49.99
        assert body["seats_available"] == 100

    def test_non_admin_cannot_create_event(self, client, user_headers):
        res = client.post("/api/events", json=event_payload(), headers=user_headers)
        assert res.status_code == 403

    def test_anonymous_cannot_create_event(self, client):
        assert client.post("/api/events", json=event_payload()).status_code == 401

    def test_duplicate_event_code_is_rejected(self, client, admin_headers, create_event):
        create_event(code="DUP-1")
        res = client.post("/api/events", json=event_payload(code="DUP-1", name="Other"), headers=admin_headers)
        assert res.status_code == 409
        assert "DUP-1" in res.json()["detail"]

    def test_event_code_uniqueness_ignores_case_and_spaces(self, client, admin_headers, create_event):
        create_event(code="ABC-1")
        res = client.post("/api/events", json=event_payload(code="  abc-1 "), headers=admin_headers)
        assert res.status_code == 409

    def test_unknown_category_is_rejected(self, client, admin_headers):
        res = client.post("/api/events", json=event_payload(category="cooking"), headers=admin_headers)
        assert res.status_code == 422

    def test_negative_price_is_rejected(self, client, admin_headers):
        res = client.post("/api/events", json=event_payload(price=-1), headers=admin_headers)
        assert res.status_code == 422

    def test_negative_seats_are_rejected(self, client, admin_headers):
        res = client.post("/api/events", json=event_payload(seats_available=-5), headers=admin_headers)
        assert res.status_code == 422

    def test_missing_fields_are_rejected(self, client, admin_headers):
        res = client.post("/api/events", json={"code": "X"}, headers=admin_headers)
        assert res.status_code == 422


class TestListEvents:
    def test_list_requires_authentication(self, client):
        assert client.get("/api/events").status_code == 401

    def test_lists_only_upcoming_events_sorted_by_date(self, client, user_headers, create_event):
        create_event(code="LATER", starts_at=future(60))
        create_event(code="SOON", starts_at=future(5))
        create_event(code="GONE", starts_at=past(2))
        res = client.get("/api/events", headers=user_headers)
        assert res.status_code == 200
        assert [e["code"] for e in res.json()] == ["SOON", "LATER"]


class TestUpdateEvent:
    def test_admin_can_update_event(self, client, admin_headers, create_event):
        ev = create_event()
        res = client.put(
            f"/api/events/{ev['id']}", json={"name": "Renamed", "price": 10}, headers=admin_headers
        )
        assert res.status_code == 200
        assert res.json()["name"] == "Renamed"
        assert res.json()["price"] == 10
        assert res.json()["venue"] == "City Arena"

    def test_update_to_existing_code_is_rejected(self, client, admin_headers, create_event):
        create_event(code="A-1")
        b = create_event(code="B-1")
        res = client.put(f"/api/events/{b['id']}", json={"code": "a-1"}, headers=admin_headers)
        assert res.status_code == 409

    def test_update_keeping_own_code_is_allowed(self, client, admin_headers, create_event):
        ev = create_event(code="SAME")
        res = client.put(f"/api/events/{ev['id']}", json={"code": "SAME", "name": "X"}, headers=admin_headers)
        assert res.status_code == 200

    def test_non_admin_cannot_update(self, client, user_headers, create_event):
        ev = create_event()
        assert client.put(f"/api/events/{ev['id']}", json={"name": "X"}, headers=user_headers).status_code == 403

    def test_update_missing_event_returns_404(self, client, admin_headers):
        assert client.put("/api/events/999", json={"name": "X"}, headers=admin_headers).status_code == 404


class TestDeleteEvent:
    def test_admin_can_delete_event(self, client, admin_headers, create_event):
        ev = create_event()
        assert client.delete(f"/api/events/{ev['id']}", headers=admin_headers).status_code == 204
        assert client.get("/api/events", headers=admin_headers).json() == []

    def test_non_admin_cannot_delete(self, client, user_headers, create_event):
        ev = create_event()
        assert client.delete(f"/api/events/{ev['id']}", headers=user_headers).status_code == 403

    def test_delete_missing_event_returns_404(self, client, admin_headers):
        assert client.delete("/api/events/999", headers=admin_headers).status_code == 404


class TestAddSeats:
    def test_admin_can_add_seats(self, client, admin_headers, create_event):
        ev = create_event(seats_available=10)
        res = client.post(f"/api/events/{ev['id']}/add-seats", json={"seats": 50}, headers=admin_headers)
        assert res.status_code == 200
        assert res.json()["seats_available"] == 60

    def test_non_admin_cannot_add_seats(self, client, user_headers, create_event):
        ev = create_event()
        res = client.post(f"/api/events/{ev['id']}/add-seats", json={"seats": 5}, headers=user_headers)
        assert res.status_code == 403

    def test_zero_or_negative_seats_rejected(self, client, admin_headers, create_event):
        ev = create_event(seats_available=10)
        for bad in (0, -3, 2.5, "5"):
            res = client.post(f"/api/events/{ev['id']}/add-seats", json={"seats": bad}, headers=admin_headers)
            assert res.status_code == 422, bad
        assert client.get("/api/events", headers=admin_headers).json()[0]["seats_available"] == 10

    def test_add_seats_to_missing_event_returns_404(self, client, admin_headers):
        res = client.post("/api/events/999/add-seats", json={"seats": 5}, headers=admin_headers)
        assert res.status_code == 404
