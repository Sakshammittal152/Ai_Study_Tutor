"""
Chat route — handles text-based Q&A with optional TTS audio response.
"""
from flask import Blueprint, request, jsonify, current_app
from llm import chat
from tts import synthesise
import base64

chat_bp = Blueprint("chat", __name__)


@chat_bp.route("/chat", methods=["POST"])
def chat_endpoint():
    """
    POST /api/chat
    Body (JSON):
        {
          "message": "What is a binary search tree?",
          "history": [                          // optional conversation history
            {"role": "user",    "content": "..."},
            {"role": "assistant","content": "..."}
          ],
          "tts": true                           // optional — return audio too
        }

    Response (JSON):
        {
          "reply": "A binary search tree is ...",
          "audio_b64": "<base64 mp3>"           // only when tts=true
        }
    """
    body = request.get_json(force=True, silent=True) or {}
    user_message = (body.get("message") or "").strip()
    history: list[dict] = body.get("history") or []
    want_tts: bool = bool(body.get("tts", False))

    if not user_message:
        return jsonify({"error": "message is required"}), 400

    # Build messages list
    messages = [
        *history,
        {"role": "user", "content": user_message},
    ]

    reply = chat(messages)

    response_payload: dict = {"reply": reply}

    if want_tts:
        try:
            audio_bytes = synthesise(reply)
            if audio_bytes:
                response_payload["audio_b64"] = base64.b64encode(audio_bytes).decode()
        except Exception as e:
            current_app.logger.warning(f"TTS failed: {e}")

    return jsonify(response_payload)
