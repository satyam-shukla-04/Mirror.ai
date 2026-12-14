import requests

from frontend.services.api import (
    BASE_URL,
    get_headers,
)

def generate_voice(
    generated_text_id=None,
    custom_text=None,
    *,
    token: str | None,
):


    payload = {}

    if generated_text_id is not None:
        payload["generated_text_id"] = generated_text_id

    if custom_text:
        payload["custom_text"] = custom_text

    response = requests.post(
        f"{BASE_URL}/voice/generate",
        headers=get_headers(token),
        json=payload,
        timeout=300,
    )


    return response


def get_voice_history(token: str | None):
    return requests.get(
        f"{BASE_URL}/voice/history",
        headers=get_headers(token),
        timeout=15,
    )


def get_reference_voice(token: str | None):
    return requests.get(
        f"{BASE_URL}/upload/voice/latest",
        headers=get_headers(token),
        timeout=15,
    )
