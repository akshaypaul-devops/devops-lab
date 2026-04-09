from flask import Flask, jsonify, request
from hsm_signer import HSMSigner
import os
import logging

app = Flask(__name__)

# ------------------------
# LOGGING
# ------------------------
logging.basicConfig(level=logging.INFO)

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


@app.route("/live")
def live():
    return jsonify({"status": "alive"}), 200


@app.route("/health")
def health():
    return jsonify({"status": "healthy"}), 200


@app.route("/secure")
def secure():
    if not is_authorized(request):
        return jsonify({"error": "unauthorized"}), 401

    return jsonify({"message": "secure access granted"})


@app.route("/sign")
def sign():
    if not is_authorized(request):
        return jsonify({"error": "unauthorized"}), 401

    try:
        data = request.args.get("data", "hello-from-stephen").encode()

        signer = HSMSigner()
        signature = signer.sign_payment(data)

        if not signature:
            logging.error("Empty signature returned")
            return jsonify({"error": "signing_failed"}), 500

        logging.info("Signing successful")

        return jsonify({
            "data": data.decode(),
            "signature": signature.hex()
        })

    except Exception as e:
        logging.exception("Signing failed")
        return jsonify({
            "error": "internal_error",
            "message": str(e)
        }), 500


# Optional: avoid favicon 404 noise
@app.route('/favicon.ico')
def favicon():
    return '', 204


# ------------------------
# ENTRYPOINT
# ------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
