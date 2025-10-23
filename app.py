import os
import logging
from flask import Flask, request, Response
import requests
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Configure CORS
CORS(
    app,
    origins="*",
    methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS", "HEAD"],
    allow_headers=["Content-Type", "Authorization", "X-Requested-With"],
)

# Configuration
TARGET_BASE_URL = os.environ.get(
    "TARGET_BASE_URL",
    "https://charting-library.tradingview-widget.com/charting_library/",
)
DEBUG = os.environ.get("DEBUG", "False").lower() == "true"
PORT = int(os.environ.get("PORT", 5000))
HOST = os.environ.get("HOST", "0.0.0.0")

# Request timeout configuration
REQUEST_TIMEOUT = int(os.environ.get("REQUEST_TIMEOUT", 30))


@app.route("/health")
def health_check():
    """Health check endpoint for monitoring"""
    return {"status": "healthy", "target_url": TARGET_BASE_URL}, 200


@app.route(
    "/",
    defaults={"path": ""},
    methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS", "HEAD"],
)
@app.route(
    "/<path:path>", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS", "HEAD"]
)
def proxy(path):
    """Proxy endpoint that forwards requests to target server"""

    # Construct the target URL
    target_url = f"{TARGET_BASE_URL.rstrip('/')}/{path}"

    # Copy query parameters
    if request.query_string:
        target_url += f"?{request.query_string.decode('utf-8')}"

    # Log the request
    logger.info(f"{request.method} {target_url} - Client: {request.remote_addr}")

    # Prepare headers (exclude problematic headers)
    excluded_request_headers = ["host", "content-length"]
    headers = {
        key: value
        for key, value in request.headers
        if key.lower() not in excluded_request_headers
    }

    # Add User-Agent if not present
    if "user-agent" not in [h.lower() for h in headers.keys()]:
        headers["User-Agent"] = "CORS-Bypass-Proxy/1.0"

    try:
        # Make the request to target server
        response = requests.request(
            method=request.method,
            url=target_url,
            headers=headers,
            data=request.get_data(),
            cookies=request.cookies,
            allow_redirects=False,
            stream=True,
            timeout=REQUEST_TIMEOUT,
            verify=True,  # Enable SSL verification in production
        )

        # Prepare response headers (exclude problematic headers)
        excluded_response_headers = [
            "content-encoding",
            "content-length",
            "transfer-encoding",
            "connection",
            "server",
            "date",
        ]

        response_headers = [
            (name, value)
            for name, value in response.headers.items()
            if name.lower() not in excluded_response_headers
        ]

        # Create Flask response
        flask_response = Response(
            response.content,
            status=response.status_code,
            headers=response_headers,
            mimetype=response.headers.get("content-type"),
        )

        # Log successful response
        logger.info(
            f"Response: {response.status_code} - Size: {len(response.content)} bytes"
        )

        return flask_response

    except requests.exceptions.Timeout:
        logger.error(f"Timeout error for {target_url}")
        return Response(
            "Request timeout - target server took too long to respond",
            status=504,
            mimetype="text/plain",
        )

    except requests.exceptions.ConnectionError:
        logger.error(f"Connection error for {target_url}")
        return Response(
            "Connection error - unable to connect to target server",
            status=502,
            mimetype="text/plain",
        )

    except requests.exceptions.RequestException as e:
        logger.error(f"Request error for {target_url}: {str(e)}")
        return Response(f"Proxy Error: {str(e)}", status=500, mimetype="text/plain")

    except Exception as e:
        logger.error(f"Unexpected error for {target_url}: {str(e)}")
        return Response("Internal server error", status=500, mimetype="text/plain")


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors by proxying to root"""
    return proxy("")


@app.errorhandler(500)
def internal_error(error):
    """Handle internal server errors"""
    logger.error(f"Internal server error: {error}")
    return Response("Internal server error", status=500, mimetype="text/plain")


# Application factory pattern for production deployment
def create_app():
    """Application factory for production deployment"""
    return app


if __name__ == "__main__":
    logger.info("CORS Bypass Proxy Server starting...")
    logger.info(f"Target Base URL: {TARGET_BASE_URL}")
    logger.info(f"Server will run on http://{HOST}:{PORT}")
    logger.info(f"Debug mode: {DEBUG}")
    logger.info(f"Request timeout: {REQUEST_TIMEOUT}s")

    app.run(host=HOST, port=PORT, debug=DEBUG)
