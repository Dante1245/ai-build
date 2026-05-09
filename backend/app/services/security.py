import keyring

SERVICE_NAME = "consented-voice-transformer"


def store_api_key(api_key: str) -> None:
    keyring.set_password(SERVICE_NAME, "elevenlabs_api_key", api_key)


def get_api_key() -> str | None:
    return keyring.get_password(SERVICE_NAME, "elevenlabs_api_key")
