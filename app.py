from flask import Flask, request, jsonify
import requests
import os
from datetime import datetime

app = Flask(__name__)

DISCORD_WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL", "")
SECRET_TOKEN = os.environ.get("SECRET_TOKEN", "")

@app.route("/", methods=["GET"])
def index():
    return "BananePresence is alive 🍌", 200

@app.route("/notify", methods=["POST"])
def notify():
    # Vérifie le token secret pour éviter que n'importe qui spam le webhook
    token = request.headers.get("X-Secret-Token", "")
    if token != SECRET_TOKEN:
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json()
    if not data:
        return jsonify({"error": "No JSON body"}), 400

    event = data.get("event", "online")  # "online" ou "offline"
    room_code = data.get("room", "N/A")
    playfab_id = data.get("playfab_id", "N/A")
    player_count = data.get("player_count", "?")
    max_players = data.get("max_players", "?")
    now = datetime.utcnow().strftime("%H:%M UTC")

    if event == "online":
        message = (
            f"🍌 **BananeVR est en ligne sur Banana Tag !**\n"
            f"🎮 Room : `{room_code}`\n"
            f"👥 Joueurs : {player_count}/{max_players}\n"
            f"🕐 {now}"
        )
    elif event == "offline":
        message = f"👋 **BananeVR a quitté Banana Tag.** (`{now}`)"
    else:
        return jsonify({"error": "Unknown event"}), 400

    if DISCORD_WEBHOOK_URL:
        resp = requests.post(DISCORD_WEBHOOK_URL, json={"content": message})
        if resp.status_code not in (200, 204):
            return jsonify({"error": "Discord webhook failed"}), 500

    return jsonify({"status": "ok", "event": event}), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
