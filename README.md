# Odia Jarvis

Odia Jarvis is a mobile-first AI voice assistant demo for Odisha: part Siri, part Jarvis, part emotional companion. It uses a React + Vite frontend, FastAPI backend, browser speech recognition for STT, browser `speechSynthesis` fallback for TTS, Sarvam TTS for real Odia voice when configured, and Groq for OpenAI-compatible LLM responses.

## Features

- Full-screen dark premium mobile assistant UI
- Big glowing mic button with listening/thinking/speaking states
- Browser speech-to-text using the Web Speech API
- Real Odia voice through Sarvam TTS with browser `speechSynthesis` fallback
- Reel Mode for larger screen-recording text
- Quick demo buttons for Jay Jagannath, GK, GF advice, Odia recipe, and phone call
- Safe call confirmation using `tel:` only after user confirmation
- Intent router with LLM responses and rule-based fallback
- SQLite memory for chat history, name, location, and preferences
- Provider placeholder for Sarvam STT

## Project Structure

```text
odia-jarvis/
├── backend/
│   ├── .env.example
│   ├── requirements.txt
│   └── app/
│       ├── config.py
│       ├── main.py
│       ├── routes/chat.py
│       └── services/
│           ├── intent_router.py
│           ├── llm_service.py
│           ├── memory_service.py
│           ├── stt_service.py
│           └── tts_service.py
└── frontend/
    ├── .env.example
    └── src/
        ├── components/
        │   ├── AssistantScreen.jsx
        │   ├── ChatBubble.jsx
        │   ├── MicButton.jsx
        │   └── ReelMode.jsx
        └── services/api.js
```

## Environment

Copy env files:

```bash
cp .env.example .env
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

Paste backend API keys in `backend/.env` only:

```bash
GROQ_API_KEY=your_groq_key_here
GROQ_MODEL=openai/gpt-oss-20b
SARVAM_API_KEY=your_sarvam_key_here
USE_MOCK_TTS=false
USE_MOCK_STT=true
SARVAM_TTS_LANGUAGE=od-IN
SARVAM_TTS_MODEL=bulbul:v3
SARVAM_TTS_SPEAKER=anushka
```

Leave `GROQ_API_KEY` empty to use safe Odia Jarvis mock replies. Leave `SARVAM_API_KEY` empty or set `USE_MOCK_TTS=true` to use browser speech synthesis fallback.

Paste frontend config in `frontend/.env`:

```bash
VITE_API_BASE_URL=http://127.0.0.1:8001
```

Never push `.env`, `backend/.env`, or `frontend/.env` to GitHub. They are ignored by `.gitignore`.

## Run Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

Backend runs at `http://127.0.0.1:8001`.

Endpoints:

- `GET /health`
- `POST /api/chat`
- `POST /api/stt`
- `POST /api/tts`
- `GET /api/history`
- `DELETE /api/history`

## Run Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`.

## Test Real Odia Voice

1. Add `SARVAM_API_KEY` in `backend/.env`.
2. Set `USE_MOCK_TTS=false`.
3. Confirm these values:

```bash
SARVAM_TTS_LANGUAGE=od-IN
SARVAM_TTS_MODEL=bulbul:v3
SARVAM_TTS_SPEAKER=anushka
```

4. Restart the backend.
5. Test directly:

```bash
curl http://127.0.0.1:8001/api/tts/test
```

6. If Sarvam succeeds, the response contains a full playable `audioUrl`, for example `http://127.0.0.1:8001/static/audio/file.wav`.
7. Open that `audioUrl` in a browser to confirm real Sarvam voice.
8. Open the frontend and tap `Jay Jagannath` or `Dalma recipe`.
9. Watch the backend console for `[TTS] Using Sarvam`. If it says `[TTS] Falling back to browser`, check the error line above it.

## Instagram Reel Demo Script

1. Open the app on mobile or mobile browser view.
2. Toggle `Reel Mode`.
3. Tap `Jay Jagannath`.
4. Tap the mic and say: `My name is Ranjan and I like gym`.
5. Tap `GF advice`.
6. Tap `Dalma recipe`.
7. Tap `Call demo`, then show the confirmation button. Do not confirm unless you want the phone dialer to open.
8. Tap `Clear Chat` to demo SQLite history clearing.

## API Response Format

```json
{
  "replyText": "Mu number detect karichi. Call karibi?",
  "intent": "phone_call",
  "action": {
    "type": "CALL",
    "phoneNumber": "9876543210"
  },
  "memoryUsed": [],
  "audioUrl": null
}
```

## Troubleshooting

- Mic does not work: use Chrome or Edge. Some browsers do not support Web Speech API.
- No Sarvam voice: check `SARVAM_API_KEY`, set `USE_MOCK_TTS=false`, restart backend, and watch backend console logs.
- Robotic voice: the frontend is using browser fallback. Confirm backend logs show `[TTS] Using Sarvam`.
- Emojis or symbols spoken aloud: backend now cleans text before TTS; restart backend after pulling changes.
- Browser fallback voice only: this is expected if Sarvam quota/key/network fails.
- No voice output: check browser autoplay/audio permissions and system volume.
- Backend error: confirm FastAPI is running at `http://127.0.0.1:8001`.
- LLM quota/key issue: check `GROQ_API_KEY`, provider quota, and `GROQ_MODEL`.
- CORS issue: set `FRONTEND_URL=http://localhost:5173` in `backend/.env`.
- Slow responses: keep prompts short and lower `LLM_MAX_TOKENS`.
- History not loading: confirm `odia_jarvis.sqlite3` is writable in the `backend/` folder.

## Safety and Cost Notes

- API keys must stay in env files. Never hardcode keys.
- The app never auto-calls. It only opens `tel:<number>` after confirmation.
- There is no fake account or key rotation logic.
- Responses are intentionally short to reduce latency and token usage.
