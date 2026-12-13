"""GET /api/events/search by name, venue, category, date range and price range."""
import pytest

from tests.conftest import future, past


@pytest.fixture
def catalogue(create_event):
    create_event(code="E1", name="Rock Fest", venue="City Arena", category="concert", price=50, starts_at=future(10))
    create_event(code="E2", name="PyCon India", venue="Convention Centre", category="conference", price=200, starts_at=future(20))
    create_event(code="E3", name="Derby Final", venue="City Stadium", category="sports", price=80, starts_at=future(40))
    create_event(code="E4", name="Hamlet", venue="Royal Theatre", category="theatre", price=30, starts_at=future(5))
    create_event(code="OLD", name="Old Rock Show", venue="City Arena", category="concert", price=10, starts_at=past(3))


def codes(res):
    assert res.status_code == 200, res.text
    return [e["code"] for e in res.json()]


def test_search_requires_auth(client):
    assert client.get("/api/events/search").status_code == 401


def test_no_filters_returns_all_upcoming(client, user_headers, catalogue):
    assert codes(client.get("/api/events/search", headers=user_headers)) == ["E4", "E1", "E2", "E3"]


def test_by_name_is_partial_and_case_insensitive(client, user_headers, catalogue):
    assert codes(client.get("/api/events/search?name=rock", headers=user_headers)) == ["E1"]


def test_by_venue(client, user_headers, catalogue):
    assert codes(client.get("/api/events/search?venue=city", headers=user_headers)) == ["E1", "E3"]


def test_by_category(client, user_headers, catalogue):
    assert codes(client.get("/api/events/search?category=sports", headers=user_headers)) == ["E3"]


def test_by_price_range(client, user_headers, catalogue):
    res = client.get("/api/events/search?min_price=40&max_price=100", headers=user_headers)
    assert codes(res) == ["E1", "E3"]


def test_by_date_range(client, user_headers, catalogue):
    res = client.get(
        "/api/events/search", params={"date_from": future(8), "date_to": future(25)}, headers=user_headers
    )
    assert codes(res) == ["E1", "E2"]


def test_filters_combine(client, user_headers, catalogue):
    res = client.get("/api/events/search?venue=city&max_price=60", headers=user_headers)
    assert codes(res) == ["E1"]


def test_free_text_query_matches_name_venue_or_code(client, user_headers, catalogue):
    assert codes(client.get("/api/events/search?q=theatre", headers=user_headers)) == ["E4"]
    assert codes(client.get("/api/events/search?q=e2", headers=user_headers)) == ["E2"]


def test_inverted_price_range_is_rejected(client, user_headers, catalogue):
    res = client.get("/api/events/search?min_price=100&max_price=10", headers=user_headers)
    assert res.status_code == 400


def test_inverted_date_range_is_rejected(client, user_headers, catalogue):
    res = client.get(
        "/api/events/search", params={"date_from": future(20), "date_to": future(5)}, headers=user_headers
    )
    assert res.status_code == 400


def test_unknown_category_is_rejected(client, user_headers, catalogue):
    assert client.get("/api/events/search?category=cooking", headers=user_headers).status_code == 422
