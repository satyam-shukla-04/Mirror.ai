import requests

from frontend.services.api import BASE_URL


def login(email: str, password: str):

    response = requests.post(
        f"{BASE_URL}/auth/login",
        json={
            "email": email,
            "password": password
        },
        timeout=15,
    )

    if response.status_code != 200:
        return None

    data = response.json()


    return data


def register(
    username: str,
    email: str,
    password: str
):

    response = requests.post(
        f"{BASE_URL}/auth/register",
        json={
            "username": username,
            "email": email,
            "password": password
        },
        timeout=15,
    )

    return response
