"""
TTS utility — converts text to speech audio bytes.

Primary  : ElevenLabs (high-quality, cloud)
Fallback : pyttsx3   (offline, no API key needed)

To force the local fallback during development set:
    USE_LOCAL_TTS=true  (env var)  or pass use_local=True to synthesise()
"""
from __future__ import annotations
import io
import os
import requests
from flask import current_app


def synthesise(text: str, use_local: bool = False) -> bytes:
    """
    Convert *text* to MP3 audio bytes.

    Returns
    -------
    bytes  Raw MP3 audio data.
    """
    if use_local or os.environ.get("USE_LOCAL_TTS", "false").lower() == "true":
        return _local_tts(text)
    return _elevenlabs_tts(text)


# ── ElevenLabs ────────────────────────────────────────────────────────────────

def _elevenlabs_tts(text: str) -> bytes:
    api_key = current_app.config["ELEVENLABS_API_KEY"]
    voice_id = current_app.config["ELEVENLABS_VOICE_ID"]

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    headers = {
        "xi-api-key": api_key,
        "Content-Type": "application/json",
        "Accept": "audio/mpeg",
    }
    payload = {
        "text": text,
        "model_id": "eleven_turbo_v2",        # fast, low-latency model
        "voice_settings": {
            "stability": 0.45,
            "similarity_boost": 0.80,
            "style": 0.10,
            "use_speaker_boost": True,
        },
    }

    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        return resp.content
    except requests.exceptions.HTTPError as e:
        if e.response is not None and e.response.status_code == 401:
            # Key missing / invalid → silent fallback to local TTS
            return _local_tts(text)
        raise
    except Exception:
        return _local_tts(text)


# ── Local pyttsx3 fallback ─────────────────────────────────────────────────────

def _local_tts(text: str) -> bytes:
    """
    Use pyttsx3 to generate a WAV file in memory and return its bytes.
    Returns empty bytes if pyttsx3 is not installed.
    """
    try:
        import pyttsx3
        import tempfile, os

        engine = pyttsx3.init()
        engine.setProperty("rate", 175)
        engine.setProperty("volume", 0.9)

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            tmp_path = f.name

        engine.save_to_file(text, tmp_path)
        engine.runAndWait()

        with open(tmp_path, "rb") as f:
            data = f.read()
        os.unlink(tmp_path)
        return data
    except Exception:
        return b""   # caller should handle empty bytes gracefully
