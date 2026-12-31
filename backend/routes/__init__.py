import os
import json
import secrets
import hashlib
from datetime import datetime

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
DATA_FILE = os.path.join(DATA_DIR, "backend_data.json")

SESSIONS = {}


def load_data():
    os.makedirs(DATA_DIR, exist_ok=True)

    if not os.path.exists(DATA_FILE):
        return {
            "users": [],
            "waste_records": [],
            "plants": [],
            "notifications": [],
            "subscriptions": [],
        }

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

        for key in [
            "users",
            "waste_records",
            "plants",
            "notifications",
            "subscriptions",
        ]:
            data.setdefault(key, [])

        return data

    except (OSError, json.JSONDecodeError):
        raise RuntimeError("Unable to read backend database")


def save_data(data):
    os.makedirs(DATA_DIR, exist_ok=True)
    temp_file = DATA_FILE + ".tmp"

    with open(temp_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

    os.replace(temp_file, DATA_FILE)


def make_id():
    return secrets.token_hex(12)


def now():
    return datetime.now().isoformat(timespec="seconds")


def send(handler, status, message, data=None):
    result = {"success": status < 400, "message": message}

    if data is not None:
        result["data"] = data

    handler.send_json(status, result)


def get_user(handler, db):
    auth = handler.headers.get("Authorization", "")

    if not auth.startswith("Bearer "):
        return None

    token = auth[7:].strip()
    user_id = SESSIONS.get(token)

    if not user_id:
        return None

    return next((u for u in db["users"] if u["id"] == user_id), None)


def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt.encode(), 200000
    ).hex()

    return salt, hashed



def dispatch(handler, method, path, data=None):
    from . import auth_routes
    from . import waste_routes
    from . import forecast_routes
    from . import biogas_routes
    from . import report_routes

    if path == "/" and method == "GET":
        return send(handler, 200, {
            "success": True,
            "message": "EcoGasPredix Backend is running!"
        })

    routes = {
        "auth": auth_routes,
        "waste": waste_routes,
        "forecast": forecast_routes,
        "biogas": biogas_routes,
        "reports": report_routes,
    }

    if path.startswith("/api/auth/"):
        module = routes["auth"]

    elif path.startswith("/api/waste/"):
        module = routes["waste"]

    elif path == "/api/forecast" or path.startswith("/api/forecast/"):
        module = routes["forecast"]

    elif path.startswith("/api/biogas/"):
        module = routes["biogas"]

    elif path.startswith("/api/reports"):
        module = routes["reports"]

    else:
        return send(handler, 404, "Route not found")

    return module.handle(handler, method, path, data or {})
