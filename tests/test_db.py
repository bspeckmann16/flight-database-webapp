from unittest.mock import MagicMock, patch

import pytest

from db import search_flights, get_connection


@pytest.fixture
def mock_database():
    """
    Replace the real PostreSQL connection with a fake connection and cursor
    """
    mock_conn = MagicMock()
    mock_cursor = MagicMock()

    mock_conn.__enter__.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.__enter__.return_value = mock_cursor

    mock_cursor.fetchall.return_value = []

    with patch("db.get_connection", return_value=mock_conn):
        yield mock_cursor

# Test 1: Search with no filters
def test_no_filters(mock_database):
    results = search_flights()

    query, params = mock_database.execute.call_args.args

    assert "FROM flight.flights" in query
    assert "WHERE" not in query
    assert "LIMIT %s" in query
    assert params == [100]
    assert results == []

# Test 2: Airport filters
def test_airport_filters(mock_database):
    search_flights(
        origin="ord",
        destination="lax"
    )

    query, params = mock_database.execute.call_args.args

    assert "origin = %s" in query
    assert "destination = %s" in query
    assert params == ["ORD", "LAX", 100]

# Test 3: Airline and flight number
def test_airline_flight_number(mock_database):
    search_flights(
        airline="9e",
        flight_number="1234"
    )

    query, params = mock_database.execute.call_args.args

    assert "airline = %s" in query
    assert "flight_number = %s" in query
    assert params == ["9E", "1234", 100]

# Test 4: Date filters
def test_date_filters(mock_database):
    search_flights(
        start_date="2024-01-01",
        end_date="2024-01-31"
    )

    query, params = mock_database.execute.call_args.args

    assert "flight_date >= %s" in query
    assert "flight_date <= %s" in query
    assert params == ["2024-01-01", "2024-01-31", 100]

# Test 5: Boolean filters
def test_boolean_filters(mock_database):
    search_flights(
        cancelled=False,
        diverted=True
    )

    query, params = mock_database.execute.call_args.args

    assert "cancelled = %s" in query
    assert "diverted = %s" in query
    assert params == [False, True, 100]

# Test 6: SQL injection protection
def test_sql_injection(mock_database):
    malicious_input = "ORD'; DROP TABLE flights; --"

    search_flights(origin=malicious_input)

    query, params = mock_database.execute.call_args.args

    assert malicious_input not in query
    assert malicious_input.upper() not in query
    assert params[0] == malicious_input.upper()
    assert "origin = %s" in query

# Test 7: Database results returned
def test_results_returned(mock_database):
    sample_flights = [
        {
            "flight_date": "2024-01-15",
            "airline": "9E",
            "origin": "ORD",
            "destination": "LAX"
        }
    ]

    mock_database.fetchall.return_value = sample_flights

    results = search_flights(origin="ORD")

    assert results == sample_flights
    assert len(results) == 1

# Test 8: TLS security
@patch.dict("db.os.environ", {"PGSSLMODE": "disable"})
def test_insecure_tls_rejected():
    with pytest.raises(RuntimeError):
        get_connection()

# Test 9: Secure TLS connection configuration
@patch("db.psycopg.connect")
@patch.dict("db.os.environ", {"PGSSLMODE": "verify-full"})
def test_secure_tls_configuration(mock_connect):
    get_connection()

    mock_connect.assert_called_once()

    kwargs = mock_connect.call_args.kwargs

    assert kwargs["sslmode"] == "verify-full"
    assert kwargs["connect_timeout"] == 10