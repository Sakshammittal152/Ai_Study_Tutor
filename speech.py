"""
Speech route — handles audio upload → ASR transcription.
"""
from flask import Blueprint, request, jsonify
from asr import transcribe_audio

speech_bp = Blueprint("speech", __name__)


@speech_bp.route("/transcribe", methods=["POST"])
def transcribe():
    """
    POST /api/transcribe
    Body (multipart/form-data):
        audio: <audio file>   (webm, ogg, wav, mp3)

    Response (JSON):
        { "transcript": "What is a deadlock?" }
    """
    if "audio" not in request.files:
        return jsonify({"error": "No audio file provided"}), 400

    audio_file = request.files["audio"]
    audio_bytes = audio_file.read()

    if not audio_bytes:
        return jsonify({"error": "Empty audio file"}), 400

    mime = audio_file.mimetype or "audio/webm"
    transcript = transcribe_audio(audio_bytes, mime)

    return jsonify({"transcript": transcript})
