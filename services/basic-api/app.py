from flask import Flask, jsonify
import datetime
import os

app = Flask(__name__)


def get_hsm_status():
    """
    Check if HSM library is accessible on the mount path.
    Returns status without exposing path details externally.
    In production: checks if PKCS11 library file exists at mount path.
    In development: checks if SoftHSM2 library is accessible.
    """
    lib_path = os.getenv("PKCS11_LIB_PATH", "")
    if not lib_path:
        return "not_configured"
    if os.path.exists(lib_path):
        return "library_accessible"
    return "library_not_found"


@app.route("/")
def home():
    return jsonify({
        "service": "payment-health-api",
        "status": "running",
        "version": "1.0.0",
        "hsm_mode": os.getenv("HSM_MODE", "softhsm")
    })


@app.route("/health")
def health():
    hsm_status = get_hsm_status()
    overall = "healthy" if hsm_status != "library_not_found" else "degraded"
    return jsonify({
        "status": overall,
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "environment": os.getenv("ENVIRONMENT", "development"),
        "checks": {
            "api": "ok",
            "hsm": hsm_status
        }
    })


@app.route("/ready")
def ready():
    return jsonify({
        "status": "ready",
        "message": "Payment service ready to accept transactions"
    }), 200


@app.route("/metrics")
def metrics():
    return jsonify({
        "requests_total": 0,
        "errors_total": 0,
        "uptime_seconds": 0
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
