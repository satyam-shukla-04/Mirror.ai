import os


BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
# Render's private service reference is provided as `host:port`.
if "://" not in BASE_URL:
    BASE_URL = f"http://{BASE_URL}"

def get_headers(token=None):

    headers = {}

    if token:
        headers["Authorization"] = f"Bearer {token}"

    return headers
