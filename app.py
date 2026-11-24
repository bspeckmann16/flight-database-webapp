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

from flask import Flask, render_template

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)