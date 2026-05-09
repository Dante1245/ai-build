from fastapi import APIRouter, File, HTTPException, UploadFile, WebSocket

from app.models.schemas import ApiKeyPayload, DeviceSelection, LiveModePayload, VoiceSettings
from app.services.audio_pipeline import get_devices, state
from app.services.config_store import load_settings, save_settings
from app.services.elevenlabs_service import list_voices, validate_api_key
from app.services.security import get_api_key, store_api_key

router = APIRouter()


@router.get("/settings")
def get_settings() -> dict:
    return load_settings()


@router.post("/consent/ack")
def acknowledge_consent() -> dict:
    settings = load_settings()
    settings["consent_accepted"] = True
    save_settings(settings)
    return {"ok": True, "message": "Consent acknowledged."}


@router.post("/settings/api-key")
async def set_api_key(payload: ApiKeyPayload) -> dict:
    if not await validate_api_key(payload.api_key):
        raise HTTPException(status_code=400, detail="Invalid ElevenLabs API key")
    store_api_key(payload.api_key)
    return {"ok": True, "validated": True}


@router.get("/voices")
async def voices() -> dict:
    api_key = get_api_key()
    if not api_key:
        raise HTTPException(status_code=400, detail="API key not configured")
    return {"voices": await list_voices(api_key)}


@router.post("/voice/upload-sample")
async def upload_voice_sample(file: UploadFile = File(...)) -> dict:
    if file.content_type not in {"audio/wav", "audio/mpeg", "audio/mp4", "audio/x-m4a"}:
        raise HTTPException(status_code=400, detail="Unsupported file type")
    # Actual ElevenLabs cloning upload is intentionally explicit user action in UI step.
    return {"ok": True, "filename": file.filename, "bytes": len(await file.read())}


@router.post("/voice/settings")
def save_voice_settings(settings: VoiceSettings) -> dict:
    data = load_settings()
    data["voice"] = settings.model_dump()
    save_settings(data)
    return {"ok": True}


@router.post("/audio/devices")
def set_devices(payload: DeviceSelection) -> dict:
    state.selected_input = payload.input_device_id
    state.selected_output = payload.output_device_id
    return {"ok": True}


@router.post("/live-mode")
def live_mode(payload: LiveModePayload) -> dict:
    if payload.enabled and not load_settings().get("consent_accepted"):
        raise HTTPException(status_code=403, detail="Consent required before enabling live mode")
    state.set_active(payload.enabled)
    return {"ok": True, "active": state.active}


@router.get("/diagnostics")
def diagnostics() -> dict:
    return {"devices": get_devices(), "latency_ms": state.last_latency_ms or 0, "mic_level": state.mic_level, "active": state.active}


@router.get("/logs")
def logs() -> dict:
    return {"entries": state.logs[-200:]}


@router.websocket("/ws/status")
async def ws_status(websocket: WebSocket):
    await websocket.accept()
    await websocket.send_json({"ai_voice_active": state.active, "indicator": "AI voice active" if state.active else "AI voice inactive", "mic_level": state.mic_level})
    await websocket.close()
