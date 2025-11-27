# main.py
from flask import Flask, jsonify, request

app = Flask(__name__)

# ------------------------------
# Temporary "database" + session
# ------------------------------
TEMP_DB = {
    "admin": "password123",
    "jeremy": "secret123",
}

current_user = None  # very simple "session" for demo


def login_user(username: str, password: str) -> bool:
    """
    Core login function using TEMP_DB.
    Returns True if login successful, False otherwise.
    """
    global current_user

    if username in TEMP_DB and TEMP_DB[username] == password:
        current_user = username
        return True

    current_user = None
    return False


def logout_user() -> None:
    """
    Logout helper to clear current_user (useful for tests).
    """
    global current_user
    current_user = None


# ------------------------------
# Flask routes
# ------------------------------

@app.route("/")
def root():
    """
    Root endpoint to check API health.
    """
    return jsonify({"status": "ok", "version": "1.0.0"})


@app.route("/add/<int:a>/<int:b>")
def add(a, b):
    """
    Simple logic function to test mathematics (addition).
    """
    return jsonify({"result": a + b})


@app.route("/login", methods=["POST"])
def login():
    """
    Login endpoint.
    Expects JSON body: {"username": "...", "password": "..."}
    Uses temporary database TEMP_DB.
    """
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"success": False, "message": "username and password required"}), 400

    if login_user(username, password):
        return jsonify(
            {
                "success": True,
                "message": "login successful",
                "user": current_user,
            }
        ), 200

    return jsonify({"success": False, "message": "invalid credentials"}), 401


@app.route("/subtract/<int:a>/<int:b>")
def subtract(a, b):
    """
    Subtract endpoint.
    Can ONLY be accessed after successful login.
    Uses global `current_user` as a very simple login flag.
    """
    if current_user is None:
        return (
            jsonify(
                {
                    "error": "unauthorized",
                    "message": "Please login first before using subtract.",
                }
            ),
            401,
        )

    return jsonify({"result": a - b, "user": current_user})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
