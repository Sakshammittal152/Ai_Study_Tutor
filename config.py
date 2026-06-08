"""
Configuration — replace dummy keys with your real credentials.
"""
import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    DEBUG = os.environ.get("DEBUG", "true").lower() == "true"

    # ── LLM (OpenRouter — pick any model below) ───────────────────────────────
    # Models available on OpenRouter that fit your spec:
    #   "qwen/qwen-2.5-72b-instruct"        (Qwen 2.5 72B)
    #   "google/gemma-3-27b-it"              (Gemma 3 27B)
    #   "mistralai/mistral-7b-instruct"      (fast fallback)
    OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "sk-or-v1-DUMMY_OPENROUTER_KEY_REPLACE_ME")
    OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
    LLM_MODEL = os.environ.get("LLM_MODEL", "qwen/qwen-2.5-72b-instruct")

    # ── ASR  (AssemblyAI — Parakeet-based streaming ASR) ─────────────────────
    # Sign up at https://www.assemblyai.com/ — free tier available.
    ASSEMBLYAI_API_KEY = os.environ.get("ASSEMBLYAI_API_KEY", "DUMMY_ASSEMBLYAI_KEY_REPLACE_ME")

    # ── TTS  (ElevenLabs — production-quality voices) ────────────────────────
    # Sign up at https://elevenlabs.io/ — free tier available.
    # Or swap for Coqui / pyttsx3 (see utils/tts.py for local fallback).
    ELEVENLABS_API_KEY = os.environ.get("ELEVENLABS_API_KEY", "DUMMY_ELEVENLABS_KEY_REPLACE_ME")
    ELEVENLABS_VOICE_ID = os.environ.get("ELEVENLABS_VOICE_ID", "EXAVITQu4vr4xnSDxMaL")  # "Bella"

    # ── In-scope subjects ─────────────────────────────────────────────────────
    IN_SCOPE_SUBJECTS = ["DSA", "DBMS", "OS", "CN", "Computer Networks",
                         "Data Structures", "Algorithms", "Operating Systems",
                         "Database Management"]

    # ── System prompt ─────────────────────────────────────────────────────────
    SYSTEM_PROMPT = """You are an expert AI Study Tutor specialising exclusively in four \
Computer Science subjects:
  1. DSA  – Data Structures & Algorithms
  2. DBMS – Database Management Systems
  3. OS   – Operating Systems
  4. CN   – Computer Networks

Guidelines:
- Give clear, concise, accurate answers. Use examples and analogies where helpful.
- Structure longer answers with short headings or numbered steps.
- If a question is outside these four subjects, politely decline and redirect the \
  student back to the supported topics. Example refusal: "I'm your CS Core tutor, so \
  I can only help with DSA, DBMS, OS, and CN. Feel free to ask me anything in those areas!"
- Never answer questions about other domains such as web dev frameworks, mobile dev, \
  general programming trivia, mathematics, physics, or personal advice.
- Keep your tone encouraging and student-friendly.
"""
