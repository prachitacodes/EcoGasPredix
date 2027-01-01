
from . import (
    load_data,
    save_data,
    make_id,
    now,
    send,
    hash_password,
    SESSIONS,
    get_user,
)

import secrets
import re


def handle(handler, method, path, data):

    db = load_data()

    # USER REGISTRATION
    if method == "POST" and path == "/api/auth/register":

        name = str(data.get("name", "")).strip()
        email = str(data.get("email", "")).strip().lower()
        password = str(data.get("password", ""))
        organization = str(data.get("organization", "")).strip()

        if not name:
            return send(handler, 400, "Name is required")

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            return send(handler, 400, "Valid email address required")

        if len(password) < 8:
            return send(handler, 400, "Password must contain at least 8 characters")

        if not organization:
            return send(handler, 400, "Organization is required")

        if any(user.get("email") == email for user in db["users"]):
            return send(handler, 409, "Email already registered")

        salt, hashed = hash_password(password)

        user = {
            "id": make_id(),
            "name": name,
            "email": email,
            "organization": organization,
            "password_salt": salt,
            "password_hash": hashed,
            "role": "operator",
            "created_at": now()
        }

        db["users"].append(user)
        save_data(db)

        return send(handler, 201, "Registration successful")

    # USER LOGIN
    if method == "POST" and path == "/api/auth/login":

        email = str(data.get("email", "")).strip().lower()
        password = str(data.get("password", ""))

        user = next(
            (item for item in db["users"] if item.get("email") == email),
            None
        )

        if not user:
            return send(handler, 401, "Invalid email or password")

        try:
            _, hashed = hash_password(password, user["password_salt"])

            if not secrets.compare_digest(hashed, user["password_hash"]):
                return send(handler, 401, "Invalid email or password")

        except (KeyError, TypeError):
            return send(handler, 401, "Invalid email or password")

        token = secrets.token_urlsafe(32)
        SESSIONS[token] = user["id"]

        return send(
            handler,
            200,
            "Login successful",
            {
                "token": token,
                "user": {
                    "id": user["id"],
                    "name": user["name"],
                    "email": user["email"],
                    "organization": user.get("organization", ""),
                    "role": user["role"]
                }
            }
        )

    # AUTHENTICATED USER
    user = get_user(handler, db)

    if not user:
        return send(handler, 401, "Authentication required")

    # GET LOGGED-IN USER
    if method == "GET" and path == "/api/auth/me":

        return send(
            handler,
            200,
            "User details retrieved",
            {
                "id": user["id"],
                "name": user["name"],
                "email": user["email"],
                "organization": user.get("organization", ""),
                "role": user["role"]
            }
        )

    # USER LOGOUT
    if method == "POST" and path == "/api/auth/logout":

        auth = handler.headers.get("Authorization", "")
        token = auth[7:].strip() if auth.startswith("Bearer ") else None

        if token:
            SESSIONS.pop(token, None)

        return send(handler, 200, "Logout successful")

    if path in ["/api/auth/me", "/api/auth/logout"]:
        return send(handler, 405, "Method not allowed")

    return send(handler, 404, "Authentication route not found")
