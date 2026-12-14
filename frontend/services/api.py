import os
import requests


BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
# Local overrides can use host:port. Render supplies a full HTTPS URL.
if "://" not in BASE_URL:
    BASE_URL = f"http://{BASE_URL}"

def get_headers(token=None):

    headers = {}

    if token:
        headers["Authorization"] = f"Bearer {token}"

    return headers


def get_api(path: str, token: str | None):
    return requests.get(f"{BASE_URL}{path}", headers=get_headers(token), timeout=15)
