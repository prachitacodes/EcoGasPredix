
from http.server import BaseHTTPRequestHandler, HTTPServer
import os
import sys

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
import json
from urllib.parse import urlparse

from ai_ml.waste_analysis import analyze_waste, load_waste_data
from ai_ml.waste_forecasting import forecast_waste
from ai_ml.feed_optimization import optimize_feed
from ai_ml.biogas_estimation import estimate_biogas


HOST = "localhost"
PORT = 8000


class EcoGasPredixHandler(BaseHTTPRequestHandler):

    def send_json(self, status_code, response):

        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

        self.wfile.write(
            json.dumps(response, default=str).encode("utf-8")
        )

    def do_OPTIONS(self):

        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):

        path = urlparse(self.path).path

        if path == "/":
            self.send_json(200, {
                "success": True,
                "message": "Welcome to EcoGasPredix API",
                "status": "Backend is running"
            })

        elif path == "/api/waste/analysis":

            data = load_waste_data()
            result = analyze_waste(data)
            self.send_json(
                200 if result.get("success") else 400,
                result
            )

        elif path == "/api/waste/forecast":

            result = forecast_waste()
            self.send_json(
                200 if result.get("success") else 400,
                result
            )

        elif path == "/api/feed/optimization":

            result = optimize_feed()
            self.send_json(
                200 if result.get("success") else 400,
                result
            )

        elif path == "/api/biogas/estimation":

            result = estimate_biogas()
            self.send_json(
                200 if result.get("success") else 400,
                result
            )

        else:
            self.send_json(404, {
                "success": False,
                "message": "API endpoint not found"
            })

    def do_POST(self):

        path = urlparse(self.path).path

        try:

            content_length = int(
                self.headers.get("Content-Length", 0)
            )

            body = self.rfile.read(content_length)

            data = json.loads(body.decode("utf-8"))

            if path == "/api/waste/analysis":

                result = analyze_waste(data)

            elif path == "/api/waste/forecast":

                result = forecast_waste(
                    historical_data=data.get("historical_data"),
                    forecast_days=data.get("forecast_days", 7)
                )

            elif path == "/api/feed/optimization":

                result = optimize_feed(data)

            elif path == "/api/biogas/estimation":

                result = estimate_biogas(data)

            else:

                self.send_json(404, {
                    "success": False,
                    "message": "API endpoint not found"
                })
                return

            self.send_json(
                200 if result.get("success") else 400,
                result
            )

        except json.JSONDecodeError:

            self.send_json(400, {
                "success": False,
                "message": "Invalid JSON data"
            })

        except Exception as error:

            self.send_json(500, {
                "success": False,
                "error": str(error)
            })


if __name__ == "__main__":

    server = HTTPServer((HOST, PORT), EcoGasPredixHandler)

    print("================================")
    print("       EcoGasPredix Backend")
    print("================================")
    print(f"Server running at http://{HOST}:{PORT}")
    print("Press CTRL + C to stop the server")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        server.server_close()
