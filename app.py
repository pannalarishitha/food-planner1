
from flask import Flask, request, jsonify, send_from_directory
import sqlite3

app = Flask(__name__)

DATABASE = "meals.db"

# Create database and table
def create_database():
    conn = sqlite3.connect(DATABASE)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS meals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            day TEXT NOT NULL,
            meal_type TEXT NOT NULL,
            meal_name TEXT NOT NULL,
            UNIQUE(day, meal_type)
        )
    """)

    conn.commit()
    conn.close()


# Home page
@app.route("/")
def home():
    return send_from_directory(".", "index.html")


# Get all meals
@app.route("/api/meals", methods=["GET"])
def get_meals():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("SELECT day, meal_type, meal_name FROM meals")
    rows = cursor.fetchall()

    conn.close()

    meals = {
        day + "-" + meal_type: meal_name
        for day, meal_type, meal_name in rows
    }

    return jsonify(meals)


# Add a new meal
@app.route("/api/meals", methods=["POST"])
def add_meal():
    data = request.get_json()

    day = data.get("day")
    meal_type = data.get("type")
    meal_name = data.get("meal")

    if not all([day, meal_type, meal_name]):
        return jsonify({"message": "All fields are required"}), 400

    conn = sqlite3.connect(DATABASE)

    try:
        conn.execute(
            "INSERT INTO meals (day, meal_type, meal_name) VALUES (?, ?, ?)",
            (day, meal_type, meal_name)
        )
        conn.commit()
        return jsonify({"message": "Meal added successfully!"})

    except sqlite3.IntegrityError:
        return jsonify({"message": "Meal already exists!"}), 409

    finally:
        conn.close()


# Replace an existing meal
@app.route("/api/meals", methods=["PUT"])
def replace_meal():
    data = request.get_json()

    day = data.get("day")
    meal_type = data.get("type")
    meal_name = data.get("meal")

    if not all([day, meal_type, meal_name]):
        return jsonify({"message": "All fields are required"}), 400

    conn = sqlite3.connect(DATABASE)

    cursor = conn.execute(
        """UPDATE meals SET meal_name = ?
           WHERE day = ? AND meal_type = ?""",
        (meal_name, day, meal_type)
    )

    conn.commit()

    if cursor.rowcount == 0:
        conn.close()
        return jsonify({"message": "No meal found!"}), 404

    conn.close()

    return jsonify({"message": "Meal replaced successfully!"})


# Remove a meal
@app.route("/api/meals", methods=["DELETE"])
def remove_meal():
    data = request.get_json()

    day = data.get("day")
    meal_type = data.get("type")

    if not all([day, meal_type]):
        return jsonify({"message": "Day and meal type are required"}), 400

    conn = sqlite3.connect(DATABASE)

    cursor = conn.execute(
        "DELETE FROM meals WHERE day = ? AND meal_type = ?",
        (day, meal_type)
    )

    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        return jsonify({"message": "No meal found!"}), 404

    return jsonify({"message": "Meal removed successfully!"})


if __name__ == "__main__":
    create_database()
    app.run(debug=True)
