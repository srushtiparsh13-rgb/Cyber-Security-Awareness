import json
import os
import uuid
from datetime import datetime, timezone
from flask import Flask, jsonify, render_template, request
from google import genai
from google.genai import types
import config

app = Flask(__name__)

client = genai.Client(api_key=config.GEMINI_API_KEY) if config.GEMINI_API_KEY else None


def load_chats() -> dict:
    if not os.path.exists(config.CHAT_LOG_FILE):
        return {}
    try:
        with open(config.CHAT_LOG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return {}


def save_chats(chats: dict) -> None:
    with open(config.CHAT_LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(chats, f, indent=2, ensure_ascii=False)


@app.route("/")
def home():
    return render_template(
        "index.html",
        bot_name=config.BOT_NAME,
        bot_description=config.BOT_DESCRIPTION,
    )


@app.route("/api/chat", methods=["POST"])
def chat():
    if client is None:
        return jsonify({"error": "GEMINI_API_KEY is missing."}), 500

    data = request.get_json(silent=True) or {}
    user_message = (data.get("message") or "").strip()
    session_id = (data.get("session_id") or "").strip() or str(uuid.uuid4())

    if not user_message:
        return jsonify({"error": "Please type a message first."}), 400

    chats = load_chats()
    history = chats.get(session_id, [])

    contents = []
    for turn in history[-12:]:
        role = "user" if turn.get("role") == "user" else "model"
        contents.append(
            types.Content(
                role=role,
                parts=[types.Part.from_text(text=turn.get("text", ""))],
            )
        )

    contents.append(
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=user_message)],
        )
    )

    try:
        response = client.models.generate_content(
            model=config.MODEL_NAME,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=config.SYSTEM_INSTRUCTION,
                temperature=0.4,
            ),
        )
        reply_text = (response.text or "I couldn't generate a reply right now.").strip()
    except Exception as exc:
        return jsonify({"error": f"Gemini request failed: {exc}"}), 502

    now = datetime.now(timezone.utc).isoformat()
    history.append({"role": "user", "text": user_message, "time": now})
    history.append({"role": "assistant", "text": reply_text, "time": now})
    chats[session_id] = history
    save_chats(chats)

    return jsonify({"session_id": session_id, "reply": reply_text})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port, debug=True)