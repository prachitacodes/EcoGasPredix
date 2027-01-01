
from . import send, get_user, load_data
from .waste_routes import convert_records_to_ai_data
import pandas as pd


def handle(handler, method, path, data):

    if method not in ["GET", "POST"]:
        return send(handler, 405, "Method not allowed")

    if path not in ["/api/biogas", "/api/biogas/estimation"]:
        return send(handler, 404, "Biogas route not found")

    db = load_data()
    user = get_user(handler, db)

    if not user:
        return send(handler, 401, "Authentication required")

    try:
        from ai_ml.biogas_estimation import estimate_biogas

        user_records = [
            record for record in db["waste_records"]
            if record.get("user_id") == user["id"]
        ]

        ai_data = convert_records_to_ai_data(user_records)

        if not ai_data:
            return send(
                handler,
                400,
                "At least one supported waste record is required."
            )

        result = estimate_biogas(
            waste_data=pd.DataFrame(ai_data)
        )

        if result.get("status") == "reference_data_required":
            return send(
                handler,
                200,
                "Verified scientific reference values are required.",
                result
            )

        return send(
            handler,
            200 if result.get("success") else 400,
            "Biogas estimation completed"
            if result.get("success")
            else "Biogas estimation failed",
            result
        )

    except Exception as error:
        return send(handler, 500, str(error))
