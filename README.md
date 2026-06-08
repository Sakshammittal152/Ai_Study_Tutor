# 🎓 AI Study Tutor

A minimal, voice-first AI study tutor for Computer Science students, covering:

| Code | Subject |
|------|---------|
| **DSA** | Data Structures & Algorithms |
| **DBMS** | Database Management Systems |
| **OS** | Operating Systems |
| **CN** | Computer Networks |

The tutor politely declines any question outside these four subjects.

---

## Architecture

```
Browser  ──►  Flask (app.py)
               ├─ /api/chat        → OpenRouter LLM  (Qwen / Gemma / Mistral)
               ├─ /api/transcribe  → AssemblyAI ASR  (Parakeet-based)
               └─ (TTS inline)     → ElevenLabs TTS
```

---

## File Structure

```
ai_study_tutor/
├── app.py               # Flask app factory + entry point
├── config.py            # All settings & API keys
├── requirements.txt
├── .env.example         # Copy to .env and fill in keys
│
├── routes/
│   ├── chat.py          # POST /api/chat
│   └── speech.py        # POST /api/transcribe
│
├── utils/
│   ├── llm.py           # OpenRouter chat completions
│   ├── asr.py           # AssemblyAI speech-to-text
│   └── tts.py           # ElevenLabs text-to-speech (+ pyttsx3 fallback)
│
├── templates/
│   └── index.html       # Single-page UI
│
└── static/
    ├── css/style.css    # Dark minimal theme
    └── js/main.js       # Chat, mic recording, TTS playback
```

---

## Quick Start

### 1. Clone / download the project

```bash
cd ai_study_tutor
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API keys

```bash
cp .env.example .env
# Edit .env and fill in your API keys (see API Keys section below)
```

Or set them directly in `config.py`.

### 5. Run the app

```bash
python app.py
```

Open **http://localhost:5000** in your browser.

---

## API Keys

### LLM — OpenRouter (free credits on sign-up)
1. Go to https://openrouter.ai/ and create an account.
2. Generate an API key and paste it as `OPENROUTER_API_KEY` in `.env`.
3. Default model: `qwen/qwen-2.5-72b-instruct` — change via `LLM_MODEL`.

### ASR — AssemblyAI (free tier: 5 hours/month)
1. Go to https://www.assemblyai.com/ and create an account.
2. Copy your API key and set `ASSEMBLYAI_API_KEY` in `.env`.

### TTS — ElevenLabs (free tier: 10k chars/month)
1. Go to https://elevenlabs.io/ and create an account.
2. Copy your API key and set `ELEVENLABS_API_KEY` in `.env`.
3. Browse voices at https://elevenlabs.io/voice-library and update `ELEVENLABS_VOICE_ID`.

---

## Running Without API Keys (Dev Mode)

| Feature | Fallback |
|---------|---------|
| LLM | Error message shown in chat |
| ASR | Type your question instead |
| TTS | Browser's built-in `speechSynthesis` (click **Speak** on any AI reply) |

To use a fully local TTS with no API key:
```bash
pip install pyttsx3
USE_LOCAL_TTS=true python app.py
```

To use a fully local ASR with no API key:
```bash
pip install faster-whisper
# Then uncomment the local fallback block at the bottom of utils/asr.py
```

---

## Features

- **Voice Input** — Click the mic button, ask your question, click again to stop.
- **Text Input** — Type in the input bar, press Enter or the send button.
- **Voice Responses** — Click the speaker icon in the toolbar to toggle TTS on/off.
- **Copy** — Hover over any AI reply to reveal the Copy button.
- **Speak** — Hover over any AI reply and click Speak to replay via browser TTS.
- **Reset** — Clears conversation history.

---

## Production Deployment

```bash
pip install gunicorn
gunicorn "app:create_app()" --bind 0.0.0.0:8000 --workers 2
```

Set `DEBUG=false` in `.env` for production.
