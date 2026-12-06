from flask import Flask, request, jsonify
import mysql.connector
import os
import time

app = Flask(__name__)

# Database configuration
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "db"),
    "user": os.getenv("DB_USER", "appuser"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME", "three_tier_db")
}


# Connect to MySQL
def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)


# Wait for MySQL and create table
def initialize_database():
    for attempt in range(30):
        try:
            connection = get_db_connection()
            cursor = connection.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    message VARCHAR(255) NOT NULL
                )
            """)

            connection.commit()
            cursor.close()
            connection.close()

            print("Database connected successfully!")
            return

        except mysql.connector.Error as error:
            print(f"Waiting for MySQL: {error}")
            time.sleep(5)

    raise RuntimeError("Could not connect to MySQL")


# Home route
@app.route("/")
def home():
    return jsonify({
        "message": "Welcome to Three-Tier Application!",
        "backend": "Python Flask",
        "database": "MySQL"
    })


# Health check
@app.route("/health")
def health():
    return jsonify({"status": "Backend is healthy"})


# Add a message
@app.route("/api/messages", methods=["POST"])
def add_message():
    data = request.get_json()

    if not data or not data.get("message"):
        return jsonify({"error": "Message is required"}), 400

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO messages (message) VALUES (%s)",
        (data["message"],)
    )

    connection.commit()

    cursor.close()
    connection.close()

    return jsonify({"message": "Data saved successfully!"}), 201


# Retrieve messages
@app.route("/api/messages", methods=["GET"])
def get_messages():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT * FROM messages")
    messages = cursor.fetchall()

    cursor.close()
    connection.close()

    return jsonify(messages)


if __name__ == "__main__":
    initialize_database()
    app.run(host="0.0.0.0", port=5000)
