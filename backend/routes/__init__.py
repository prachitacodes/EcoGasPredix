
import os
import json
import secrets
import hashlib
from datetime import datetime

# ==========================================
# 1. PATH CONFIGURATION
# ==========================================

BACKEND_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

DATA_DIR = os.path.join(BACKEND_DIR, "data")
DATA_FILE = os.path.join(DATA_DIR, "backend_data.json")

SESSIONS = {}


# ==========================================
# 2. DATABASE FUNCTIONS (TEMPORARY JSON)
# ==========================================

def load_data():

    os.makedirs(DATA_DIR, exist_ok=True)

    if not os.path.exists(DATA_FILE):
        return {
            "users": [],
            "waste_records": [],
            "plants": [],
            "notifications": [],
            "subscriptions": []
        }

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        for key in [
            "users",
            "waste_records",
            "plants",
            "notifications",
            "subscriptions"
        ]:
            data.setdefault(key, [])

        return data

    except (OSError, json.JSONDecodeError):
        raise RuntimeError("Unable to read temporary database.")


def save_data(data):

    os.makedirs(DATA_DIR, exist_ok=True)

    temp_file = DATA_FILE + ".tmp"

    with open(temp_file, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

    os.replace(temp_file, DATA_FILE)


# ==========================================
# 3. COMMON UTILITIES
# ==========================================

def make_id():
    return secrets.token_hex(12)


def now():
    return datetime.now().isoformat(timespec="seconds")


def send(handler, status, message, data=None):

    response = {
        "success": status < 400,
        "message": message
    }

    if data is not None:
        response["data"] = data

    handler.send_json(status, response)


# ==========================================
# 4. PASSWORD SECURITY
# ==========================================

def hash_password(password, salt=None):

    salt = salt or secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        600000
    ).hex()

    return salt, hashed


# ==========================================
# 5. USER AUTHENTICATION
# ==========================================

def get_user(handler, db):

    auth = handler.headers.get("Authorization", "")

    if not auth.startswith("Bearer "):
        return None

    token = auth[7:].strip()

    user_id = SESSIONS.get(token)

    if not user_id:
        return None

    return next(
        (user for user in db["users"] if user.get("id") == user_id),
        None
    )


# ==========================================
# 6. API ROUTE DISPATCHER
# ==========================================

def dispatch(handler, method, path, data=None):

    from . import auth_routes
    from . import waste_routes
    from . import forecast_routes
    from . import biogas_routes
    from . import report_routes
    from . import food_prediction_routes

    data = data or {}

    # Root endpoint
    if path == "/" and method == "GET":

        return send(
            handler,
            200,
            "EcoGasPredix Backend is running!"
        )

    # Authentication routes
    if path.startswith("/api/auth/"):

        return auth_routes.handle(
            handler, method, path, data
        )

    # Food Prediction
    if path == "/api/food-prediction":

        return food_prediction_routes.handle(
            handler, method, path, data
        )

    # Waste routes
    if path.startswith("/api/waste/"):

        if path == "/api/waste/forecast":
            return forecast_routes.handle(
                handler, method, "/api/forecast", data
            )

        return waste_routes.handle(
            handler, method, path, data
        )

    # Forecast routes
    if path == "/api/forecast" or path.startswith("/api/forecast/"):

        return forecast_routes.handle(
            handler, method, path, data
        )

    # Feed optimization
    if path.startswith("/api/feed/"):

        if path == "/api/feed/optimization":
            return waste_routes.handle(
                handler, method, path, data
            )

    # Biogas estimation
    if path.startswith("/api/biogas/"):

        return biogas_routes.handle(
            handler, method, path, data
        )

    # Reports
    if path.startswith("/api/reports"):

        return report_routes.handle(
            handler, method, path, data
        )

    return send(
        handler,
        404,
        "API route not found"
    )
