from nicegui import app


def save_generated_text_id(text_id: int):
    app.storage.user["generated_text_id"] = text_id


def get_generated_text_id():
    return app.storage.user.get("generated_text_id")
