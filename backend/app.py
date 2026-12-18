
import sys
import pandas as pd

from pathlib import Path

from flask import Flask, request, jsonify, send_from_directory, session
from flask_cors import CORS
from mysql.connector import Error


BASE_DIR = Path(__file__).resolve().parent.parent


# CONNECT PROJECT FOLDERS

sys.path.insert(0, str(BASE_DIR / "rule_based"))

sys.path.insert(0, str(BASE_DIR / "ml"))

sys.path.insert(0, str(BASE_DIR / "database"))

sys.path.insert(0, str(BASE_DIR / "backend"))


# IMPORT DETECTION APPROACHES

from rule_based_detector import detect_url

from ml_detector import predict_url

from recommendation import final_recommendation

from scan_history import save_scan, get_history

from authentication import configure_authentication, require_csrf, require_login


app = Flask(__name__)

CORS(app, origins=[
    "http://127.0.0.1:8000", "http://127.0.0.1:8080",
    "http://localhost:8000", "http://localhost:8080"
], supports_credentials=True)
configure_authentication(app)


# HOME API

@app.route("/", methods=["GET"])
@app.route("/health", methods=["GET"])
def home():

    if request.path == "/" and app.config.get("SERVE_FRONTEND"):
        return send_from_directory(BASE_DIR / "frontend", "index.html")

    return jsonify({
        "message": "URL Shield API is running",
        "status": "success"
    })


@app.route("/style.css", methods=["GET"])
@app.route("/script.js", methods=["GET"])
def frontend_asset():
    return send_from_directory(BASE_DIR / "frontend", request.path.lstrip("/"))


# URL DETECTION API

@app.route("/detect", methods=["POST"])
@require_login
@require_csrf
def detect():

    try:

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return jsonify({
                "error": "Invalid request data"
            }), 400

        url = data.get("url", "")

        if not isinstance(url, str):

            return jsonify({
                "error": "URL must be text"
            }), 400

        url = url.strip()

        if not url:

            return jsonify({
                "error": "URL cannot be empty"
            }), 400


        # RULE-BASED DETECTION

        rule_result = detect_url(url)


        # DECISION TREE DETECTION

        ml_result = predict_url(url)


        # FINAL RECOMMENDATION

        final_result = final_recommendation(
            rule_result,
            ml_result
        )


        # SAVE DATABASE RECORD

        history_saved = True

        try:

            save_scan(
                session["user_id"],
                url,
                rule_result,
                ml_result,
                final_result
            )

        except Error:

            history_saved = False

            app.logger.exception(
                "Database save failed"
            )


        # RETURN ALL RESULTS

        return jsonify({

            "status": "success",

            "url": url,

            "rule_based": rule_result,

            "machine_learning": ml_result,


            "final_recommendation": final_result,

            "agreement": final_result["agreement"],

            "history_saved": history_saved

        })

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400

    except Exception:

        app.logger.exception("Detection failed")

        return jsonify({
            "error": "Internal detection error"
        }), 500


# SCAN HISTORY API

@app.route("/history", methods=["GET"])
@require_login
def history():

    try:

        records = get_history(session["user_id"])

        return jsonify({

            "status": "success",

            "history": records

        })

    except Exception:

        app.logger.exception("History loading failed")

        return jsonify({

            "error": "Unable to retrieve scan history"

        }), 500


# RESEARCH PERFORMANCE API

@app.route("/performance", methods=["GET"])
def performance():

    try:

        file_path = (
            BASE_DIR /
            "documentation" /
            "final_comparison.csv"
        )

        results = pd.read_csv(file_path)

        return jsonify({

            "status": "success",

            "performance": results.to_dict(
                orient="records"
            )

        })

    except Exception:

        return jsonify({

            "error": "Unable to load performance"

        }), 500


# START FLASK SERVER

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
