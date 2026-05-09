import json
from pathlib import Path
from threading import Lock
from typing import Any

DATA_DIR = Path.home() / ".consented_voice_app"
DATA_DIR.mkdir(parents=True, exist_ok=True)
SETTINGS_FILE = DATA_DIR / "settings.json"
lock = Lock()

DEFAULT_SETTINGS: dict[str, Any] = {
    "consent_accepted": False,
    "voice": {
        "voice_id": "",
        "stability": 0.5,
        "similarity_boost": 0.75,
        "style": 0.0,
        "latency_optimization": 3,
        "output_volume": 1.0,
        "watermark_enabled": True,
    },
}


def load_settings() -> dict[str, Any]:
    with lock:
        if not SETTINGS_FILE.exists():
            save_settings(DEFAULT_SETTINGS)
        return json.loads(SETTINGS_FILE.read_text())


def save_settings(data: dict[str, Any]) -> None:
    with lock:
        SETTINGS_FILE.write_text(json.dumps(data, indent=2))
