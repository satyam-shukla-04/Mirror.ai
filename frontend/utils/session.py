from nicegui import app


def save_token(jwt: str):
    app.storage.user["access_token"] = jwt
    app.storage.user.pop("generated_text_id", None)


def get_token():
    return app.storage.user.get("access_token")


def clear_token():
    app.storage.user.pop("access_token", None)
    app.storage.user.pop("generated_text_id", None)
