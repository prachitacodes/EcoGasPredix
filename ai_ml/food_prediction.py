
import math
from datetime import date


FOOD_CATEGORIES = {
    "food waste",
    "food_waste",
    "cooked food waste",
    "mixed food waste"
}


def predict_food_waste(
    historical_records,
    total_students,
    attendance,
    food_cooked,
    prediction_date
):
    try:
        total_students = float(total_students)
        attendance = float(attendance)
        food_cooked = float(food_cooked)

        if not all(math.isfinite(value) for value in [
            total_students, attendance, food_cooked
        ]):
            raise ValueError("Invalid input values.")

        if total_students <= 0:
            raise ValueError("Total students must be greater than zero.")

        if attendance < 0 or attendance > total_students:
            raise ValueError(
                "Attendance must be between zero and total students."
            )

        if food_cooked <= 0:
            raise ValueError("Food cooked must be greater than zero.")

        prediction_date = date.fromisoformat(prediction_date)

        daily_data = {}

        for record in historical_records:

            waste_type = str(
                record.get("waste_type", "")
            ).strip().lower()

            if waste_type not in FOOD_CATEGORIES:
                continue

            record_date = date.fromisoformat(
                str(record.get("date", ""))[:10]
            )

            # Do not use current or future records.
            if record_date >= prediction_date:
                continue

            quantity = float(record.get("quantity", 0))
            past_attendance = float(record.get("attendance", 0))
            past_cooked = float(record.get("food_cooked", 0))

            if not all(math.isfinite(value) for value in [
                quantity, past_attendance, past_cooked
            ]):
                raise ValueError("Invalid historical record.")

            if quantity < 0 or past_attendance < 0 or past_cooked < 0:
                raise ValueError("Negative historical values found.")

            day = record_date.isoformat()

            if day not in daily_data:
                daily_data[day] = {
                    "waste": 0.0,
                    "attendance": 0.0,
                    "food_cooked": 0.0,
                    "latest_record": ""
                }

            daily = daily_data[day]

            # Add waste quantities from each food category.
            daily["waste"] += quantity

            # Keep attendance and cooked food only once per day.
            created_at = str(record.get("created_at", ""))

            if created_at >= daily["latest_record"]:
                daily["attendance"] = past_attendance
                daily["food_cooked"] = past_cooked
                daily["latest_record"] = created_at

        historical_waste = 0.0
        historical_attendance = 0.0

        for daily in daily_data.values():
            if daily["attendance"] > 0:
                historical_waste += daily["waste"]
                historical_attendance += daily["attendance"]

        if historical_attendance > 0:

            average_waste = (
                historical_waste / historical_attendance
            )

            predicted_waste = average_waste * attendance

            source = (
                "Estimated using your historical daily food waste records."
            )

        else:
            predicted_waste = (
                food_cooked * 0.15 *
                (attendance / total_students)
            )

            source = (
                "Demo estimate: historical attendance data "
                "is not available yet."
            )

        predicted_waste = min(
            max(predicted_waste, 0),
            food_cooked
        )

        return {
            "success": True,
            "predicted_food_waste": round(predicted_waste, 2),
            "average_waste_per_student": round(
                historical_waste / historical_attendance, 4
            ) if historical_attendance > 0 else None,
            "historical_days_used": sum(
                1 for item in daily_data.values()
                if item["attendance"] > 0
            ),
            "prediction_source": source
        }

    except (ValueError, TypeError, OverflowError) as error:
        return {
            "success": False,
            "message": str(error)
        }
