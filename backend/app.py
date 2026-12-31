
from http.server import BaseHTTPRequestHandler, HTTPServer
import os
import sys
import json
from urllib.parse import urlparse

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from routes import dispatch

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
        dispatch(self, "GET", path)

    def do_POST(self):
        path = urlparse(self.path).path

        try:
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)

            data = json.loads(body.decode("utf-8")) if body else {}

            dispatch(self, "POST", path, data)

        except json.JSONDecodeError:
            self.send_json(400, {
                "success": False,
                "message": "Invalid JSON"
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
