import os
import requests
from flask import Flask, send_from_directory, jsonify, request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GEMINI_URL = (
    "https://generativelanguage.googleapis.com/v1beta/"
    "models/gemini-flash-latest:generateContent"
)

@app.route("/")
def home():
    return send_from_directory(BASE_DIR, "index.html")

@app.route("/test")
def test():
    return jsonify({"status": "ASHOK AI backend running"})

@app.route("/chat", methods=["POST"])
def chat():
    body = request.get_json(silent=True) or {}
    message = str(body.get("message", "")).strip()

    if not message:
        return jsonify({"reply": "Please type a message."}), 400

    if not GEMINI_API_KEY:
        return jsonify({
            "reply": "Gemini API key is not configured. Add GEMINI_API_KEY in hosting environment variables."
        }), 500

    try:
        response = requests.post(
            GEMINI_URL,
            headers={"x-goog-api-key": GEMINI_API_KEY},
            json={"contents": [{"parts": [{"text": message}]}]},
            timeout=60
        )
        data = response.json()

        if not response.ok:
            error_message = data.get("error", {}).get("message", "Gemini API request failed.")
            return jsonify({"reply": error_message}), response.status_code

        candidates = data.get("candidates", [])
        parts = candidates[0].get("content", {}).get("parts", []) if candidates else []
        reply = "".join(part.get("text", "") for part in parts).strip()

        if not reply:
            reply = "I couldn't generate a reply. Please try again."

        return jsonify({"reply": reply})

    except requests.Timeout:
        return jsonify({"reply": "Gemini took too long to respond. Please try again."}), 504
    except requests.RequestException:
        return jsonify({"reply": "Network error while contacting Gemini. Please try again."}), 502
    except (ValueError, KeyError, IndexError, TypeError):
        return jsonify({"reply": "Unexpected response from Gemini. Please try again."}), 502

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
