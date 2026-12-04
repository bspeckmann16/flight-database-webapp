"""
This file handles communication between your Flask application and PostgreSQL.

Its responsibilities include:
- Connecting to PostgreSQL on AWS EC2.
- Executing SQL queries.
- Returning query results.
- Handling database connection errors.
"""

import os
import psycopg
from psycopg.rows import dict_row

MAX_RESULTS = 100

FLIGHT_COLUMNS = """
    flight_date,
    airline,
    flight_number,
    origin,
    destination,
    departure_delay,
    arrival_delay,
    cancelled,
    cancellation_code,
    diverted,
    distance
"""

def get_connection():
    if os.environ.get("PGSSLMODE") != "verify-full":
        raise RuntimeError("PGSSLMODE must be verify-full")

    return psycopg.connect(
        sslmode="verify-full",
        connect_timeout=10,
        row_factory=dict_row
    )

def search_flights(
        origin=None,
        destination=None,
        airline=None,
        flight_number=None,
        start_date=None,
        end_date=None,
        cancelled=None,
        diverted=None
):
    """
    Connect to PostgreSQL
    Execute a parameterized query
    Return matching flights
    """

    conditions = []
    params = []

    if origin:
        conditions.append("origin = %s")
        params.append(origin.upper())

    if destination:
        conditions.append("destination = %s")
        params.append(destination.upper())

    if airline:
        conditions.append("airline = %s")
        params.append(airline.upper())

    if flight_number:
        conditions.append("flight_number = %s")
        params.append(flight_number)

    if start_date:
        conditions.append("flight_date >= %s")
        params.append(start_date)

    if end_date:
        conditions.append("flight_date <= %s")
        params.append(end_date)

    if cancelled is not None:
        conditions.append("cancelled = %s")
        params.append(cancelled)

    if diverted is not None:
        conditions.append("diverted = %s")
        params.append(diverted)

    query = f"SELECT {FLIGHT_COLUMNS} FROM flight.flights"

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    query += """
        ORDER BY flight_date DESC, flight_number
        LIMIT %s
    """

    params.append(MAX_RESULTS)

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, params)
            return cursor.fetchall()

        
