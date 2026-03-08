from flask import Flask, request, jsonify
import requests
import os
from datetime import datetime

app = Flask(__name__)

# ── Tout est côté serveur, rien dans Unity ──────────────────────────────────
DISCORD_WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL", "")
BANANEVR_PLAYFAB_ID = os.environ.get("BANANEVR_PLAYFAB_ID", "")
PLAYFAB_TITLE_ID    = os.environ.get("PLAYFAB_TITLE_ID", "")
PLAYFAB_SECRET_KEY  = os.environ.get("PLAYFAB_SECRET_KEY", "")

def validate_session_ticket(session_ticket: str) -> str | None:
    """
    Valide le session ticket auprès de PlayFab.
    Retourne le PlayFab ID si valide, None sinon.
    """
    url = f"https://{PLAYFAB_TITLE_ID}.playfabapi.com/Server/AuthenticateSessionTicket"
    headers = {
        "Content-Type": "application/json",
        "X-SecretKey": PLAYFAB_SECRET_KEY
    }
    body = {"SessionTicket": session_ticket}

    try:
        resp = requests.post(url, json=body, headers=headers, timeout=5)
        data = resp.json()
        if resp.status_code == 200 and data.get("code") == 200:
            return data["data"]["UserInfo"]["PlayFabId"]
    except Exception as e:
        print(f"[PlayFab] Erreur validation : {e}")

    return None

def send_discord(message: str):
    if DISCORD_WEBHOOK_URL:
        requests.post(DISCORD_WEBHOOK_URL, json={"content": message})

@app.route("/", methods=["GET"])
def index():
    return "BananePresence is alive 🍌", 200

@app.route("/notify", methods=["POST"])
def notify():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No JSON body"}), 400

    session_ticket = data.get("session_ticket", "")
    event          = data.get("event", "online")
    room_code      = data.get("room", "N/A")
    player_count   = data.get("player_count", "?")
    max_players    = data.get("max_players", "?")

    if not session_ticket:
        return jsonify({"error": "Missing session_ticket"}), 400

    # Valide le ticket auprès de PlayFab
    playfab_id = validate_session_ticket(session_ticket)
    if not playfab_id:
        return jsonify({"error": "Invalid session ticket"}), 401

    # Vérifie que c'est bien BananeVR
    if playfab_id != BANANEVR_PLAYFAB_ID:
        return jsonify({"error": "Not BananeVR"}), 403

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

    send_discord(message)
    return jsonify({"status": "ok"}), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
