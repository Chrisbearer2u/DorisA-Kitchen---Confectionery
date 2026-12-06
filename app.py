import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory


BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = os.environ.get("DATABASE_PATH", str(BASE_DIR / "inquiries.db"))

app = Flask(__name__)


SERVICES = [
    {
        "name": "Nigerian Delicacies",
        "description": "Jollof Rice, Fried Rice, Pounded Yam, Egusi Soup, Afang Soup, Pepper Soup and much more.",
        "image": "Naija Cuisine.png",
    },
    {
        "name": "Continental Cuisine",
        "description": "A variety of international and intercontinental dishes prepared with premium ingredients.",
        "image": "Continental.png",
    },
    {
        "name": "Cakes & Confectionery",
        "description": "Wedding cakes, birthday cakes, anniversary cakes, pastries and desserts.",
        "image": "Cakes.png",
    },
    {
        "name": "Small Chops",
        "description": "Samosa, Spring Rolls, Puff Puff, Meat Pie, Chicken Pie and assorted finger foods.",
        "image": "Pastries.png",
    },
    {
        "name": "Catering Services",
        "description": "Outdoor and indoor catering services for weddings, birthdays, meetings and corporate events.",
        "image": "Catering.png",
    },
    {
        "name": "Event Services",
        "description": "Professional food and event support tailored to your special occasions.",
        "image": "Event.png",
    },
]


def get_database():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    connection = get_database()
    try:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS inquiries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        connection.commit()
    finally:
        connection.close()


@app.route("/")
def index():
    return send_from_directory(BASE_DIR, "index.html")


@app.route("/<path:filename>")
def assets(filename):
    if (BASE_DIR / filename).is_file():
        return send_from_directory(BASE_DIR, filename)
    return jsonify({"error": "Not found"}), 404


@app.route("/api/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/api/services")
def services():
    return jsonify({"services": SERVICES})


@app.route("/api/contact", methods=["POST"])
def contact():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "A JSON request body is required"}), 400

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip()
    phone = str(data.get("phone", "")).strip()
    message = str(data.get("message", "")).strip()

    if not name or not email or not message:
        return jsonify({"error": "Name, email, and message are required"}), 400
    if len(name) > 100 or len(email) > 254 or len(phone) > 50 or len(message) > 5000:
        return jsonify({"error": "One or more fields exceed the allowed length"}), 400
    if "@" not in email or "." not in email:
        return jsonify({"error": "A valid email address is required"}), 400

    created_at = datetime.now(timezone.utc).isoformat()
    connection = get_database()
    try:
        cursor = connection.execute(
            """
            INSERT INTO inquiries (name, email, phone, message, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (name, email, phone, message, created_at),
        )
        connection.commit()
    finally:
        connection.close()

    return jsonify({
        "message": "Thank you. Your inquiry has been received.",
        "id": cursor.lastrowid,
    }), 201


initialize_database()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=True)
