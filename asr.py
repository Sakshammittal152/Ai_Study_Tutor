"""
ASR utility — transcribes audio using AssemblyAI (Parakeet-based engine).

AssemblyAI automatically selects their best ASR model (which is powered by
NVIDIA Parakeet under the hood for English). For other languages or a fully
local approach, swap for faster-whisper (see commented block at the bottom).
"""
from __future__ import annotations
import time
import requests
from flask import current_app


def transcribe_audio(audio_bytes: bytes, mime_type: str = "audio/webm") -> str:
    """
    Upload raw audio bytes to AssemblyAI and return the transcript.

    Parameters
    ----------
    audio_bytes : bytes  Raw audio data (webm/ogg/wav/mp3 all accepted).
    mime_type   : str    MIME type of the audio.

    Returns
    -------
    str  The transcribed text, or an error message.
    """
    api_key = current_app.config["ASSEMBLYAI_API_KEY"]
    headers = {"authorization": api_key}

    # ── Step 1: Upload audio ───────────────────────a───────────────────────────
    try:
        upload_resp = requests.post(
            "https://api.assemblyai.com/v2/upload",
            headers=headers,
            data=audio_bytes,
            timeout=30,
        )
        upload_resp.raise_for_status()
        audio_url = upload_resp.json()["upload_url"]
    except Exception as e:
        return f"⚠️ ASR upload error: {e}"

    # ── Step 2: Request transcription ─────────────────────────────────────────
    try:
        transcript_resp = requests.post(
            "https://api.assemblyai.com/v2/transcript",
            headers={**headers, "content-type": "application/json"},
            json={"audio_url": audio_url, "language_code": "en"},
            timeout=30,
        )
        transcript_resp.raise_for_status()
        transcript_id = transcript_resp.json()["id"]
    except Exception as e:
        return f"⚠️ ASR request error: {e}"

    # ── Step 3: Poll for result ───────────────────────────────────────────────
    polling_url = f"https://api.assemblyai.com/v2/transcript/{transcript_id}"
    for _ in range(60):          # wait up to ~60 s
        try:
            poll = requests.get(polling_url, headers=headers, timeout=15)
            poll.raise_for_status()
            result = poll.json()
            status = result.get("status")
            if status == "completed":
                return result.get("text", "").strip()
            elif status == "error":
                return f"⚠️ ASR failed: {result.get('error', 'unknown error')}"
        except Exception as e:
            return f"⚠️ ASR poll error: {e}"
        time.sleep(1)

    return "⚠️ ASR timed out. Please try again."


# ─────────────────────────────────────────────────────────────────────────────
# LOCAL FALLBACK (no API key needed) — uncomment and pip install faster-whisper
# ─────────────────────────────────────────────────────────────────────────────
# import io, tempfile, os
# from faster_whisper import WhisperModel
# _model = None
# def _get_model():
#     global _model
#     if _model is None:
#         _model = WhisperModel("base", compute_type="int8")
#     return _model
#
# def transcribe_audio(audio_bytes: bytes, mime_type: str = "audio/webm") -> str:
#     with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as f:
#         f.write(audio_bytes)
#         tmp = f.name
#     try:
#         segs, _ = _get_model().transcribe(tmp, beam_size=5)
#         return " ".join(s.text for s in segs).strip()
#     finally:
#         os.unlink(tmp)
