from pydantic import BaseModel, Field


class ApiKeyPayload(BaseModel):
    api_key: str = Field(min_length=20)


class VoiceSettings(BaseModel):
    voice_id: str = ""
    stability: float = 0.5
    similarity_boost: float = 0.75
    style: float = 0.0
    latency_optimization: int = 3
    output_volume: float = 1.0
    watermark_enabled: bool = True


class LiveModePayload(BaseModel):
    enabled: bool


class DeviceSelection(BaseModel):
    input_device_id: int | None = None
    output_device_id: int | None = None
