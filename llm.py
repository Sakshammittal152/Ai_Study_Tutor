"""
LLM utility — calls OpenRouter (supports Qwen, Gemma, Mistral, etc.)
"""
from __future__ import annotations
import requests
import os

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
LLM_MODEL = "qwen/qwen3-235b-a22b"

SYSTEM_PROMPT = """
You are an AI Study Tutor.
Help students learn concepts clearly, step-by-step.
"""


def chat(messages: list[dict], stream: bool = False) -> str:
    """
    Send a list of messages to the configured LLM and return the assistant reply.
    """

    # Prepend system message
    if not messages or messages[0].get("role") != "system":
        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + messages

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:5000",
        "X-Title": "AI Study Tutor",
    }

    payload = {
        "model": LLM_MODEL,
        "messages": messages,
        "max_tokens": 1024,
        "temperature": 0.4,
    }

    try:
        response = requests.post(
            f"{OPENROUTER_BASE_URL}/chat/completions",
            headers=headers,
            json=payload,
            timeout=60,
        )

        response.raise_for_status()
        data = response.json()

        return data["choices"][0]["message"]["content"]

    except requests.exceptions.HTTPError as e:
        if e.response is not None and e.response.status_code == 401:
            return "⚠️ Invalid OpenRouter API key."
        raise

    except Exception as e:
        return f"⚠️ LLM error: {str(e)}"
