import requests

from frontend.services.api import (
    BASE_URL,
    get_headers
)

def generate_text(prompt: str, token: str | None):

    response = requests.post(
        f"{BASE_URL}/generate/text",
        headers=get_headers(token),
        json={
            "prompt": prompt
        },
        timeout=75,
    )

    return response
