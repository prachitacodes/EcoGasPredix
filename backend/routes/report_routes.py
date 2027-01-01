
from . import load_data, send, get_user
from datetime import date
import csv
import io


def handle(handler, method, path, data):

    if method != "GET":
        return send(handler, 405, "Method not allowed")

    if path not in ["/api/reports", "/api/reports/export"]:
        return send(handler, 404, "Report route not found")

    db = load_data()
    user = get_user(handler, db)

    if not user:
        return send(handler, 401, "Authentication required")

    records = [
        record for record in db["waste_records"]
        if record.get("user_id") == user["id"]
    ]

    if path == "/api/reports":

        total_waste = sum(
            float(record.get("quantity", 0))
            for record in records
        )

        report = {
            "total_records": len(records),
            "total_waste_kg": round(total_waste, 2),
            "generated_at": date.today().isoformat(),
            "records": records
        }

        return send(
            handler,
            200,
            "Report generated successfully",
            report
        )

    if path == "/api/reports/export":

        output = io.StringIO()

        fieldnames = [
            "id",
            "plant_id",
            "quantity",
            "waste_type",
            "date",
            "notes",
            "created_at"
        ]

        writer = csv.DictWriter(
            output,
            fieldnames=fieldnames,
            extrasaction="ignore"
        )

        writer.writeheader()
        writer.writerows(records)

        csv_data = output.getvalue().encode("utf-8")

        handler.send_response(200)
        handler.send_header(
            "Content-Type",
            "text/csv; charset=utf-8"
        )
        handler.send_header(
            "Content-Disposition",
            'attachment; filename="ecogaspredix_report.csv"'
        )
        handler.send_header(
            "Content-Length",
            str(len(csv_data))
        )
        handler.send_header(
            "Access-Control-Allow-Origin",
            "*"
        )
        handler.end_headers()

        handler.wfile.write(csv_data)

        return

