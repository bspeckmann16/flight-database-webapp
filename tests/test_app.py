import pytest
from unittest.mock import patch
from psycopg import OperationalError

from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client

# Test 1: hompage loads successfully
def test_homepage(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"Flight Performance Dashboard" in response.data

# Test 2: Search passes filters correctly
@patch("app.search_flights")
def test_search_filters(mock_search, client):
    mock_search.return_value = []

    response = client.get(
        "/search?origin=ord&destination=lax"
        "&airline=9e&flight_number=1234"
        "&start_date=2024-01-01"
        "&end_date=2024-01-31"
        "&cancelled=true&diverted=false"
    )

    assert response.status_code == 200

    mock_search.assert_called_once_with(
        origin="ORD",
        destination="LAX",
        airline="9E",
        flight_number="1234",
        start_date="2024-01-01",
        end_date="2024-01-31",
        cancelled=True,
        diverted=False
    )

# Test 3: Empty search results
@patch("app.search_flights")
def test_empty_results(mock_search, client):
    mock_search.return_value = []

    response = client.get("/search?origin=ZZZ")

    assert response.status_code == 200
    assert b"No flights match" in response.data

# Test 4: Invalid data format
def test_invalid_date(client):
    response = client.get(
        "/search?start_date=not-a-date"
    )

    assert response.status_code == 400
    assert b"Invalid isoformat string" in response.data

# Test 5: Start date after end date
def test_reversed_dates(client):
    response = client.get(
        "/search?start_date=2024-02-01"
        "&end_date=2024-01-01"
    )

    assert response.status_code == 400
    assert b"Start date must be before end date" in response.data

# Test 6: Invalid cancellation filter
def test_invalid_cancelled(client):
    response = client.get("/search?cancelled=maybe")

    assert response.status_code == 400
    assert b"Invalid status filter" in response.data

# Test 7: Database connection failure
@patch("app.search_flights")
def test_database_failure(mock_search, client):
    mock_search.side_effect = OperationalError(
        "Simulated database failure"
    )

    response = client.get("/search?origin=ORD")

    assert response.status_code == 503
    assert b"Database temporarily unavailable" in response.data
    assert b"Simulated database failure" not in response.data

# Test 8: Search returns actual flight records
@patch("app.search_flights")
def test_search_results(mock_search, client):
    mock_search.return_value = [
        {
            "flight_date": "2024-01-15",
            "airline": "9E",
            "flight_number": "1234",
            "origin": "ORD",
            "destination": "LAX",
            "departure_delay": 15,
            "arrival_delay": -3,
            "cancelled": False,
            "cancelleation_code": None,
            "diverted": False,
            "distance": 1744
        }
    ]

    response = client.get("/search?origin=ORD")

    assert response.status_code == 200
    assert b"1234" in response.data
    assert b"ORD" in response.data
    assert b"LAX" in response.data
    assert b"-3 min" in response.data