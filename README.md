# Consented Voice Transformation Live-Call App

A real local-first app for consented voice transformation workflows with visible AI disclosure and activity logs.

## What is working now
- FastAPI backend with persistent settings, consent gate, device discovery, live-mode start/stop, diagnostics, and logs.
- Real audio passthrough pipeline (mic input -> selected output device) via `sounddevice` to support live routing into a virtual cable.
- ElevenLabs API key validation + voice list loading.
- React web dashboard on localhost for consent, setup, API settings, upload, controls, live mode, routing guide, and diagnostics.

## Safety controls
- Consent must be accepted before live mode can be enabled.
- UI and backend expose visible `AI voice active` indicator state.
- Logs record activation/deactivation and runtime pipeline errors.
- Watermark/disclosure option is part of voice settings and surfaced in UI.
- No impersonation/fraud tooling is included.

## Install
### Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173`.

## ElevenLabs setup
1. Enter API key in API Settings and click **Validate Key**.
2. Click **Load Voices** to retrieve available voices.
3. API key is stored in OS keychain via `keyring` and never logged.

## Virtual audio cable setup
- Windows 10/11: install VB-CABLE and pick it as output in this app and as microphone in call apps.
- macOS Intel/Apple Silicon: install BlackHole 2ch and select it similarly.

## Call app setup
- Zoom / Discord / Teams / WhatsApp Desktop: set microphone device to your virtual cable output device.

## Troubleshooting
See `docs/troubleshooting.md`.
