from . import load_data, send, get_user
from urllib.parse import urlparse, parse_qs
from datetime import date
import csv
import io


def handle(handler, method, path, data):

    db = load_data()
    user = get_user(handler, db)

    if not user:
        return send(handler, 401, "Authentication required")

    if path == "/api/reports" and method == "GET":

        records = [r for r in db["waste_records"] if r["user_id"] == user["id"]]

        total_waste = sum(float(r.get("quantity", 0)) for r in records)

        report = {
            "total_records": len(records),
            "total_waste": total_waste,
            "generated_at": date.today().isoformat(),
            "records": records,
        }

        return send(handler, 200, "Report generated", report)

    if path == "/api/reports/export" and method == "GET":

        records = [r for r in db["waste_records"] if r["user_id"] == user["id"]]

        output = io.StringIO()

        writer = csv.DictWriter(
            output,
            fieldnames=[
                "id",
                "plant_id",
                "quantity",
                "waste_type",
                "date",
                "notes",
                "created_at",
            ],
            extrasaction="ignore",
        )

        writer.writeheader()
        writer.writerows(records)

        csv_data = output.getvalue().encode("utf-8")

        handler.send_response(200)
        handler.send_header("Content-Type", "text/csv; charset=utf-8")
        handler.send_header(
            "Content-Disposition", 'attachment; filename="ecogaspredix_report.csv"'
        )
        handler.send_header("Content-Length", str(len(csv_data)))
        handler.send_header("Access-Control-Allow-Origin", "*")
        handler.end_headers()
        handler.wfile.write(csv_data)

        return

    return send(handler, 404, "Report route not found")
