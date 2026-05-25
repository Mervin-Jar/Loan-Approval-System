import httpx
from config.settings import settings

BASE_URL = f"http://localhost:{settings.fastapi_port}"


async def submit_loan_application(payload: dict) -> dict:
    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(f"{BASE_URL}/loan/apply", json=payload)
        response.raise_for_status()
        return response.json()


def submit_loan_application_sync(payload: dict) -> dict:
    with httpx.Client(timeout=120.0) as client:
        response = client.post(f"{BASE_URL}/loan/apply", json=payload)
        response.raise_for_status()
        return response.json()
