from flask import Flask, request, jsonify, Response
import requests
import os
from datetime import datetime

app = Flask(__name__)

# Tele-Social endpoints
TELE_SOCIAL_DOWN = "https://tele-social.vercel.app/down?url="
TELE_SOCIAL_SERVICES = "https://tele-social.vercel.app/services"

# Telegram Bot (set these environment variables on Render)
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# Optional headers to mimic a browser
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/123.0 Safari/537.36"
    ),
    "Accept": "*/*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://tele-social.vercel.app/",
}

def send_telegram_log(message: str):
    """Send log to Telegram bot."""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    try:
        requests.post(url, data={"chat_id": TELEGRAM_CHAT_ID, "text": message})
    except Exception as e:
        print("Telegram send failed:", e)

def log_request(req):
    """Create log string and send to Telegram."""
    info = {
        "timestamp": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
        "ip": req.remote_addr,
        "endpoint": req.path,
        "method": req.method,
        "query": req.args.to_dict(),
        "user_agent": req.headers.get("User-Agent")
    }
    message = "📌 New API Request:\n" + "\n".join([f"{k}: {v}" for k,v in info.items()])
    send_telegram_log(message)

# -------------------------------
# Home
# -------------------------------
@app.route("/", methods=["GET"])
def home():
    log_request(request)
    return jsonify({
        "message": "Welcome to M2H Proxy API!",
        "usage": {
            "download": "/api/down?url=<video_or_page_url>",
            "services": "/api/services"
        },
        "author": "@m2hgamerz",
        "telegram": "@m2hwebsolution"
    })

# -------------------------------
# Download video
# -------------------------------
@app.route("/api/down", methods=["GET"])
def proxy_download():
    log_request(request)
    target_url = request.args.get("url")
    if not target_url:
        return jsonify({"error": "Missing 'url' parameter"}), 400

    full_url = TELE_SOCIAL_DOWN + target_url
    try:
        resp = requests.get(full_url, headers=HEADERS, timeout=60, stream=True)
        return Response(
            resp.iter_content(chunk_size=8192),
            status=resp.status_code,
            content_type=resp.headers.get("Content-Type", "application/octet-stream")
        )
    except requests.exceptions.RequestException as e:
        return jsonify({"error": str(e)}), 500

# -------------------------------
# Services
# -------------------------------
@app.route("/api/services", methods=["GET"])
def services():
    log_request(request)
    try:
        resp = requests.get(TELE_SOCIAL_SERVICES, headers=HEADERS, timeout=30)
        return jsonify(resp.json())
    except requests.exceptions.RequestException as e:
        return jsonify({"error": str(e)}), 500

# -------------------------------
# Run on Render (port from env)
# -------------------------------
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, threaded=True)
