import os
import requests
from flask import Flask, send_from_directory, jsonify, request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__)

API_KEY = "AQ.Ab8RN6LcBFd6l0F4xkiJxiU38QABqWpwtHKEGQtmFmrEWIgPiA"
URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"

@app.route("/")
def home():
    for root, dirs, files in os.walk(BASE_DIR):
        for f in files:
            if f.lower().startswith("index.htm"):
                return send_from_directory(root, f, mimetype="text/html", max_age=0)
    return "index.html kedaikkala: " + BASE_DIR

@app.route("/chat", methods=["POST"])
def chat():
    msg = (request.get_json() or {}).get("message", "")
    print("Message:", msg, flush=True)
    try:
        r = requests.post(URL, headers={"x-goog-api-key": API_KEY},
            json={"contents": [{"parts": [{"text": msg}]}]}, timeout=20)
        print("Gemini status:", r.status_code, flush=True)
        data = r.json()
        if not r.ok:
            return jsonify({"reply": data["error"]["message"]})
        parts = data["candidates"][0]["content"]["parts"]
        return jsonify({"reply": "".join(p.get("text", "") for p in parts)})
    except Exception as e:
        print("Error:", type(e).__name__, flush=True)
        return jsonify({"reply": "Error: " + type(e).__name__})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)