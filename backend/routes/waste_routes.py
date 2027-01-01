
from . import load_data, save_data, make_id, now, send, get_user
from datetime import date
from urllib.parse import urlparse, parse_qs
import pandas as pd
import math


# ==========================================
# WASTE CATEGORY MAPPING
# ==========================================

CATEGORY_MAP = {
    "food waste": "food_waste_kg",
    "food_waste": "food_waste_kg",
    "cooked food waste": "food_waste_kg",
    "mixed food waste": "food_waste_kg",
    "vegetable waste": "vegetable_waste_kg",
    "vegetable_waste": "vegetable_waste_kg",
    "fruit waste": "fruit_waste_kg",
    "fruit_waste": "fruit_waste_kg",
}

ALLOWED_CATEGORIES = [
    "Food Waste",
    "Vegetable Waste",
    "Fruit Waste",
    "Cooked Food Waste",
    "Mixed Food Waste",
    "Other"
]


# ==========================================
# CONVERT DATABASE RECORDS FOR AI/ML
# ==========================================

def convert_records_to_ai_data(records):

    daily_data = {}

    for record in records:

        waste_type = str(
            record.get("waste_type", "")
        ).strip().lower()

        column = CATEGORY_MAP.get(waste_type)

        if not column:
            continue

        quantity = float(record.get("quantity", 0))

        if not math.isfinite(quantity) or quantity < 0:
            raise ValueError("Invalid waste quantity found.")

        record_date = str(record.get("date", ""))

        if not record_date:
            raise ValueError("Waste record date is missing.")

        day = record_date[:10]

        if day not in daily_data:
            daily_data[day] = {
                "date": day,
                "food_waste_kg": 0.0,
                "vegetable_waste_kg": 0.0,
                "fruit_waste_kg": 0.0
            }

        daily_data[day][column] += quantity

    return sorted(
        daily_data.values(),
        key=lambda item: item["date"]
    )


# ==========================================
# VALIDATE OPTIONAL NUMERIC FIELDS
# ==========================================

def get_non_negative_number(data, field):

    try:
        value = float(data.get(field) or 0)

        if not math.isfinite(value) or value < 0:
            raise ValueError

        return value

    except (ValueError, TypeError):
        raise ValueError(f"Invalid value for {field}.")


# ==========================================
# MAIN ROUTE HANDLER
# ==========================================

def handle(handler, method, path, data):

    db = load_data()
    user = get_user(handler, db)

    if not user:
        return send(handler, 401, "Authentication required")

    user_records = [
        record for record in db["waste_records"]
        if record.get("user_id") == user["id"]
    ]

    # ======================================
    # GET WASTE RECORDS
    # ======================================

    if path == "/api/waste/records" and method == "GET":

        plant_id = parse_qs(
            urlparse(handler.path).query
        ).get("plant_id", [None])[0]

        records = user_records

        if plant_id:
            records = [
                record for record in records
                if record.get("plant_id") == plant_id
            ]

        records.sort(
            key=lambda record: record.get("created_at", ""),
            reverse=True
        )

        return send(
            handler, 200, "Waste records retrieved", records
        )

    # ======================================
    # ADD WASTE RECORD
    # ======================================

    if path == "/api/waste/records" and method == "POST":

        try:
            quantity = float(data.get("quantity"))

            if not math.isfinite(quantity) or quantity <= 0:
                raise ValueError

        except (ValueError, TypeError):
            return send(handler, 400, "Valid waste quantity required")

        waste_type = str(data.get("waste_type", "")).strip()

        if waste_type.lower() not in [
            category.lower() for category in ALLOWED_CATEGORIES
        ]:
            return send(
                handler,
                400,
                "Please select a valid waste category."
            )

        try:
            student_count = get_non_negative_number(
                data, "student_count"
            )

            attendance = get_non_negative_number(
                data, "attendance"
            )

            food_cooked = get_non_negative_number(
                data, "food_cooked"
            )

        except ValueError as error:
            return send(handler, 400, str(error))

        if student_count > 0 and attendance > student_count:
            return send(
                handler,
                400,
                "Attendance cannot exceed total students."
            )

        record_date = str(
            data.get("date") or date.today().isoformat()
        )

        try:
            date.fromisoformat(record_date)
        except ValueError:
            return send(
                handler, 400, "Invalid date format. Use YYYY-MM-DD."
            )

        record = {
            "id": make_id(),
            "user_id": user["id"],
            "plant_id": data.get("plant_id"),
            "quantity": quantity,
            "waste_type": waste_type,
            "date": record_date,
            "student_count": student_count,
            "attendance": attendance,
            "food_cooked": food_cooked,
            "notes": str(data.get("notes", "")),
            "created_at": now()
        }

        db["waste_records"].append(record)
        save_data(db)

        return send(
            handler, 201, "Waste record added", record
        )

    # ======================================
    # DELETE WASTE RECORD
    # ======================================

    if path == "/api/waste/records" and method == "DELETE":

        record_id = parse_qs(
            urlparse(handler.path).query
        ).get("id", [None])[0]

        record = next(
            (
                item for item in user_records
                if item.get("id") == record_id
            ),
            None
        )

        if not record:
            return send(handler, 404, "Record not found")

        db["waste_records"].remove(record)
        save_data(db)

        return send(handler, 200, "Waste record deleted")

    # ======================================
    # WASTE HISTORY
    # ======================================

    if path == "/api/waste/history" and method == "GET":

        return send(
            handler, 200, "Historical records retrieved", user_records
        )

    # ======================================
    # WASTE ANALYSIS
    # ======================================

    if path == "/api/waste/analysis" and method in ["GET", "POST"]:

        try:
            from ai_ml.waste_analysis import analyze_waste

            ai_data = convert_records_to_ai_data(user_records)

            if not ai_data:
                return send(
                    handler, 400,
                    "At least one supported waste record is required."
                )

            waste_df = pd.DataFrame(ai_data)

            result = analyze_waste(waste_df)

            return send(
                handler,
                200 if result.get("success") else 400,
                "Waste analysis completed"
                if result.get("success")
                else "Analysis failed",
                result
            )

        except Exception as error:
            return send(handler, 500, str(error))

    # ======================================
    # FEED OPTIMIZATION
    # ======================================

    if path == "/api/feed/optimization" and method in ["GET", "POST"]:

        try:
            from ai_ml.feed_optimization import (
                analyze_feedstock,
                optimize_feed
            )

            ai_data = convert_records_to_ai_data(user_records)

            if not ai_data:
                return send(
                    handler, 400,
                    "At least one supported waste record is required."
                )

            waste_df = pd.DataFrame(ai_data)

            plant_parameters = data.get("plant_parameters")

            if plant_parameters is not None and not isinstance(
                plant_parameters, dict
            ):
                return send(
                    handler, 400,
                    "Plant parameters must be provided as an object."
                )

            feedstock_analysis = analyze_feedstock(waste_df)

            result = optimize_feed(
                waste_data=waste_df,
                plant_parameters=plant_parameters
            )

            if not isinstance(result, dict):
                raise ValueError("Invalid feed optimization response.")

            result["feedstock_analysis"] = feedstock_analysis

            return send(
                handler,
                200 if result.get("success") else 400,
                "Feed optimization completed"
                if result.get("success")
                else "Feed optimization failed",
                result
            )

        except Exception as error:
            return send(handler, 500, str(error))

    # ======================================
    # METHOD NOT ALLOWED
    # ======================================

    supported_paths = [
        "/api/waste/records",
        "/api/waste/history",
        "/api/waste/analysis",
        "/api/feed/optimization"
    ]

    if path in supported_paths:
        return send(handler, 405, "Method not allowed")

    return send(handler, 404, "Waste route not found")
