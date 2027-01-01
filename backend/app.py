
from http.server import BaseHTTPRequestHandler, HTTPServer
import os
import sys
import json
from urllib.parse import urlparse


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from routes import dispatch


HOST = "localhost"
PORT = 8000
MAX_REQUEST_SIZE = 1024 * 1024  # 1 MB


# ==========================================
# 2. BACKEND REQUEST HANDLER
# ==========================================

class EcoGasPredixHandler(BaseHTTPRequestHandler):

    def send_json(self, status_code, response):

        response_body = json.dumps(
            response,
            default=str
        ).encode("utf-8")

        self.send_response(status_code)

        self.send_header(
            "Content-Type",
            "application/json; charset=utf-8"
        )

        self.send_header(
            "Content-Length",
            str(len(response_body))
        )

        self.send_header(
            "Access-Control-Allow-Origin",
            "*"
        )

        self.send_header(
            "Access-Control-Allow-Methods",
            "GET, POST, DELETE, OPTIONS"
        )

        self.send_header(
            "Access-Control-Allow-Headers",
            "Content-Type, Authorization"
        )

        self.end_headers()

        self.wfile.write(response_body)

    # ======================================
    # CORS PREFLIGHT
    # ======================================

    def do_OPTIONS(self):

        self.send_response(200)

        self.send_header(
            "Access-Control-Allow-Origin",
            "*"
        )

        self.send_header(
            "Access-Control-Allow-Methods",
            "GET, POST, DELETE, OPTIONS"
        )

        self.send_header(
            "Access-Control-Allow-Headers",
            "Content-Type, Authorization"
        )

        self.end_headers()

    # ======================================
    # GET REQUEST
    # ======================================

    def do_GET(self):

        path = urlparse(self.path).path

        try:
            dispatch(
                self,
                "GET",
                path
            )

        except Exception as error:

            print("GET Error:", error)

            self.send_json(500, {
                "success": False,
                "message": "Internal server error"
            })

    # ======================================
    # POST REQUEST
    # ======================================

    def do_POST(self):

        path = urlparse(self.path).path

        try:

            length = int(
                self.headers.get("Content-Length", 0)
            )

            if length < 0 or length > MAX_REQUEST_SIZE:
                return self.send_json(413, {
                    "success": False,
                    "message": "Request body too large"
                })

            body = self.rfile.read(length)

            data = json.loads(
                body.decode("utf-8")
            ) if body else {}

            if not isinstance(data, dict):
                return self.send_json(400, {
                    "success": False,
                    "message": "JSON body must be an object"
                })

            dispatch(
                self,
                "POST",
                path,
                data
            )

        except (json.JSONDecodeError, UnicodeDecodeError):

            self.send_json(400, {
                "success": False,
                "message": "Invalid JSON request"
            })

        except (ValueError, TypeError):

            self.send_json(400, {
                "success": False,
                "message": "Invalid request data"
            })

        except Exception as error:

            print("POST Error:", error)

            self.send_json(500, {
                "success": False,
                "message": "Internal server error"
            })

    # ======================================
    # DELETE REQUEST
    # ======================================

    def do_DELETE(self):

        path = urlparse(self.path).path

        try:
            dispatch(
                self,
                "DELETE",
                path
            )

        except Exception as error:

            print("DELETE Error:", error)

            self.send_json(500, {
                "success": False,
                "message": "Internal server error"
            })


# ==========================================
# 3. START SERVER
# ==========================================

if __name__ == "__main__":

    server = HTTPServer(
        (HOST, PORT),
        EcoGasPredixHandler
    )

    print("================================")
    print("       EcoGasPredix Backend")
    print("================================")
    print(f"Server running at http://{HOST}:{PORT}")
    print("Press CTRL + C to stop the server")

    try:
        server.serve_forever()

    except KeyboardInterrupt:
        print("\nServer stopped.")

    finally:
        server.server_close()
