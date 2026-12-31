from . import load_data, save_data, make_id, now, send, get_user
from datetime import date
from urllib.parse import urlparse, parse_qs


def handle(handler, method, path, data):

    db = load_data()
    user = get_user(handler, db)

    if not user:
        return send(handler, 401, "Authentication required")

    if path == "/api/waste/records" and method == "GET":

        records = [r for r in db["waste_records"] if r["user_id"] == user["id"]]

        plant_id = parse_qs(urlparse(handler.path).query).get("plant_id", [None])[0]

        if plant_id:
            records = [r for r in records if r.get("plant_id") == plant_id]

        records.sort(key=lambda r: r.get("created_at", ""), reverse=True)

        return send(handler, 200, "Waste records retrieved", records)

    if path == "/api/waste/records" and method == "POST":

        try:
            quantity = float(data.get("quantity", 0))
            if quantity <= 0:
                raise ValueError
        except (ValueError, TypeError):
            return send(handler, 400, "Valid waste quantity required")

        record = {
            "id": make_id(),
            "user_id": user["id"],
            "plant_id": data.get("plant_id"),
            "quantity": quantity,
            "waste_type": data.get("waste_type", "Food Waste"),
            "date": data.get("date", date.today().isoformat()),
            "notes": data.get("notes", ""),
            "created_at": now(),
        }

        db["waste_records"].append(record)
        save_data(db)

        return send(handler, 201, "Waste record added", record)

    if path == "/api/waste/records" and method == "DELETE":

        record_id = parse_qs(urlparse(handler.path).query).get("id", [None])[0]

        record = next(
            (
                r
                for r in db["waste_records"]
                if r["id"] == record_id and r["user_id"] == user["id"]
            ),
            None,
        )

        if not record:
            return send(handler, 404, "Record not found")

        db["waste_records"].remove(record)
        save_data(db)

        return send(handler, 200, "Waste record deleted")

    if path == "/api/waste/history" and method == "GET":

        records = [r for r in db["waste_records"] if r["user_id"] == user["id"]]

        return send(handler, 200, "Historical records retrieved", records)

    return send(handler, 404, "Waste route not found")
