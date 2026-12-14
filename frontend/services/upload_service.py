import requests

from frontend.services.api import BASE_URL, get_headers


def upload_file(kind: str, filename: str, content: bytes, token: str | None):
    return requests.post(
        f"{BASE_URL}/upload/{kind}",
        headers=get_headers(token),
        files={"file": (filename, content)},
        timeout=75,
    )
