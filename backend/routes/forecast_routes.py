from . import send, get_user, load_data


def handle(handler, method, path, data):

    db = load_data()
    user = get_user(handler, db)

    if not user:
        return send(handler, 401, "Authentication required")

    if path not in ["/api/forecast", "/api/forecast/waste"]:
        return send(handler, 404, "Forecast route not found")

    if method not in ["GET", "POST"]:
        return send(handler, 405, "Method not allowed")

    try:
        from ai_ml.waste_forecasting import forecast_waste

        historical_data = data.get("historical_data")

        if historical_data is None:
            historical_data = [
                r for r in db["waste_records"] if r["user_id"] == user["id"]
            ]

        forecast_days = data.get("forecast_days", 7)

        forecast_days = int(forecast_days)

        if not 1 <= forecast_days <= 365:
            return send(handler, 400, "Forecast days must be between 1 and 365")

        result = forecast_waste(
            historical_data=historical_data, forecast_days=forecast_days
        )

        return send(
            handler,
            200 if result.get("success") else 400,
            "Forecast completed" if result.get("success") else "Forecast failed",
            result,
        )

    except ImportError:
        return send(handler, 503, "Forecasting module is not available")

    except Exception as error:
        return send(handler, 500, str(error))
