
from . import load_data, send, get_user
from datetime import date


def handle(handler, method, path, data):

    if method != "POST":
        return send(handler, 405, "Method not allowed")

    if path != "/api/food-prediction":
        return send(handler, 404, "Food prediction route not found")

    db = load_data()
    user = get_user(handler, db)

    if not user:
        return send(handler, 401, "Authentication required")

    try:
        prediction_date = str(data.get("date", ""))

        try:
            date.fromisoformat(prediction_date)
        except ValueError:
            return send(
                handler, 400,
                "Invalid prediction date. Use YYYY-MM-DD."
            )

        total_students = data.get("total_students")
        attendance = data.get("attendance")
        food_cooked = data.get("food_cooked")

        historical_records = [
            record for record in db["waste_records"]
            if record.get("user_id") == user["id"]
        ]

        from ai_ml.food_prediction import predict_food_waste

        result = predict_food_waste(
            historical_records=historical_records,
            total_students=total_students,
            attendance=attendance,
            food_cooked=food_cooked,
            prediction_date=prediction_date
        )

        if not result.get("success"):
            return send(
                handler, 400,
                result.get("message", "Prediction failed.")
            )

        result["prediction_date"] = prediction_date

        return send(
            handler, 200,
            "Food waste prediction completed",
            result
        )

    except Exception as error:
        return send(handler, 500, str(error))
