import httpx

BASE_URL = "https://api.elevenlabs.io/v1"


async def validate_api_key(api_key: str) -> bool:
    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.get(f"{BASE_URL}/voices", headers={"xi-api-key": api_key})
        return response.status_code == 200


async def list_voices(api_key: str) -> list[dict]:
    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.get(f"{BASE_URL}/voices", headers={"xi-api-key": api_key})
        response.raise_for_status()
        payload = response.json()
        return payload.get("voices", [])
