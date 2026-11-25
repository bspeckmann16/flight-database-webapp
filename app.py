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

app = Flask(__name__)

# Sample data for development only.
# Later, this will be replaced with PostgreSQL queries
flights = [
    {
        "flight_date": "2024-01-15",
        "airline": "United Airlines",
        "origin": "ORD",
        "destination": "LAX",
        "departure_delay": 15,
        "arrival_delay": 8,
        "cancelled": False
    },
    {
        "flight_date": "2024-01-15",
        "airline": "American Airlines",
        "origin": "ORD",
        "destination": "DFW",
        "departure_delay": 0,
        "arrival_delay": -5,
        "cancelled": False
    },
    {
        "flight_date": "2024-01-16",
        "airline": "Delta Air Lines",
        "origin": "ATL",
        "destination": "JFK",
        "departure_delay": 35,
        "arrival_delay": 28,
        "cancelled": False
    },
    {
        "flight_date": "2024-01-17",
        "airline": "United Airlines",
        "origin": "ORD",
        "destination": "DEN",
        "departure_delay": None,
        "arrival_delay": None,
        "cancelled": True
    },
    {
        "flight_date": "2024-01-18",
        "airline": "Southwest Airlines",
        "origin": "DEN",
        "destination": "LAS",
        "departure_delay": 10,
        "arrival_delay": 3,
        "cancelled": False
    }
]

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/search")
def search():
    # Get filters from the search form
    origin = request.args.get("origin", "").strip().upper()
    destination = request.args.get("destination", "").strip().upper()
    airline = request.args.get("airline", "").strip().lower()
    start_date = request.args.get("start_date", "").strip()
    end_date = request.args.get("end_date", "").strip()

    # Validate optional dates
    try:
        if start_date:
            date.fromisoformat(start_date)
        if end_date:
            date.fromisoformat(end_date)
    except ValueError:
        return "Invalid date format.", 400

    if start_date and end_date and start_date > end_date:
        return "Start date cannot be after end date.", 400

    # Filter sample flight records
    results = []

    for flight in flights:
        if origin and flight["origin"] != origin:
            continue

        if destination and flight["destination"] != destination:
            continue

        if airline and airline not in flight["airline"].lower():
            continue

        if start_date and flight["flight_date"] < start_date:
            continue

        if end_date and flight["flight_date"] > end_date:
            continue

        results.append(flight)

    return render_template(
        "results.html",
        flights=results
    )

if __name__ == "__main__":
    app.run(debug=True)