"""
Main flask application
This is the entry point of your web application.

Its responsibilities include:
- Starting the Flask server.
- Displaying the homepage.
- Receiving search requests from users.
- Calling functions that query PostgreSQL.
- Sending query results back to the webpage.
"""

from datetime import date
from flask import Flask, render_template, request
from psycopg import Error as DatabaseError

from db import search_flights

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")

def parse_boolean(value):
    if value == "true":
        return True
    if value == "false":
        return False
    if value in ("", "all"):
        return None
    raise ValueError("Invalid status filter")

@app.route("/search")
def search():
    try:
        origin = request.args.get(
            "origin", ""
        ).strip().upper()

        destination = request.args.get(
            "destination", ""
        ).strip().upper()

        airline = request.args.get(
            "airline", ""
        ).strip().upper()

        flight_number = request.args.get(
            "flight_number", ""
        ).strip()

        start_date = request.args.get(
            "start_date", ""
        ).strip()

        end_date = request.args.get(
            "end_date", ""
        ).strip()

        cancelled = parse_boolean(
            request.args.get("cancelled", "all")
        )

        diverted = parse_boolean(
            request.args.get("diverted", "all")
        )

        if start_date:
            date.fromisoformat(start_date)

        if end_date:
            date.fromisoformat(end_date)

        if start_date and end_date:
            if start_date > end_date:
                raise ValueError(
                    "Start date must be before end date"
                )

        flights = search_flights(
            origin=origin,
            destination=destination,
            airline=airline,
            flight_number=flight_number,
            start_date=start_date or None,
            end_date = end_date or None,
            cancelled=cancelled,
            diverted=diverted
        )

        return render_template(
            "results.html",
            flights=flights
        )

    except ValueError as error:
        return render_template(
            "index.html",
            error=str(error)
        ), 400

    except (DatabaseError, OSError):
        app.logger.exception("Flight search failed")
        return render_template(
            "index.html",
            error="Database temporarily unavailable."
        ), 503

    
if __name__ == "__main__":
    app.run(debug=True)