
from . import send, get_user, load_data
from .waste_routes import convert_records_to_ai_data
import pandas as pd


def handle(handler, method, path, data):

    if method not in ["GET", "POST"]:
        return send(handler, 405, "Method not allowed")

    if path not in ["/api/forecast", "/api/forecast/waste"]:
        return send(handler, 404, "Forecast route not found")

    db = load_data()
    user = get_user(handler, db)

    if not user:
        return send(handler, 401, "Authentication required")

    try:
        from ai_ml.waste_forecasting import forecast_waste

        user_records = [
            record for record in db["waste_records"]
            if record.get("user_id") == user["id"]
        ]

        ai_data = convert_records_to_ai_data(user_records)

        if len(ai_data) < 5:
            return send(
                handler,
                400,
                "At least 5 valid daily waste records are required for forecasting."
            )

        forecast_days = data.get("forecast_days", 7)

        if isinstance(forecast_days, bool):
            raise ValueError("Forecast days must be between 1 and 30.")

        forecast_days = int(forecast_days)

        if not 1 <= forecast_days <= 30:
            raise ValueError("Forecast days must be between 1 and 30.")

        result = forecast_waste(
            historical_data=pd.DataFrame(ai_data),
            forecast_days=forecast_days
        )

        return send(
            handler,
            200 if result.get("success") else 400,
            "Forecast completed" if result.get("success") else "Forecast failed",
            result
        )

    except (ValueError, TypeError) as error:
        return send(handler, 400, str(error))

    except Exception as error:
        return send(handler, 500, str(error))
