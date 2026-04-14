from flask import Flask, jsonify, request
import os
import logging

# ------------------------
# LOGGING SETUP
# ------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

# ------------------------
# SAFE IMPORT (HSM optional)
# ------------------------
try:
    from hsm_signer import HSMSigner
    logging.info("HSMSigner imported successfully")
except Exception as e:
    logging.error(f"HSM import failed: {str(e)}")
    HSMSigner = None

# ------------------------
# RATE LIMITING
# ------------------------
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

app = Flask(__name__)

limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=["10 per minute"]
)

# ------------------------
# AUTH FUNCTION
# ------------------------
def is_authorized(req):
    api_key = req.headers.get("x-api-key")
    return api_key == os.environ.get("API_KEY")

# ------------------------
# ROUTES
# ------------------------

@app.route("/")
def home():
    return jsonify({
        "service": "hsm-secure-api",
        "status": "running"
    })


@app.route("/health")
def health():
    return jsonify({"status": "healthy"}), 200


@app.route("/sign")
@limiter.limit("5 per minute")
def sign():
    try:
        # AUTH
        if not is_authorized(request):
            logging.warning("Unauthorized request")
            return jsonify({"error": "unauthorized"}), 401

        data = request.args.get("data")

        # VALIDATION
        if not data:
            return jsonify({"error": "missing data parameter"}), 400

        if len(data) > 256:
            return jsonify({"error": "data too large"}), 400

        logging.info(f"Sign request received: {data}")

        # HSM check
        if HSMSigner is None:
            logging.error("HSM not initialized - check logs")
            return jsonify({
                "error": "HSM initialization failed"
            }), 500

        signer = HSMSigner()
        signature = signer.sign_payment(data.encode())

        logging.info("Signing successful")

        return jsonify({
            "data": data,
            "signature": signature.hex()
        })

    except Exception as e:
        logging.error(f"Signing failed: {str(e)}")

        return jsonify({
            "error": "internal server error"
        }), 500


@app.route('/favicon.ico')
def favicon():
    return '', 204


# ------------------------
# ENTRYPOINT
# ------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
