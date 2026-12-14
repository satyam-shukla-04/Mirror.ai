from nicegui import events, run, ui
from requests.exceptions import RequestException

from frontend.components.navbar import navbar
from frontend.services.upload_service import upload_file
from frontend.utils.session import get_token


async def handle_upload(event: events.UploadEventArguments, kind: str):
    token = get_token()
    if not token:
        ui.notify("Sign in to upload a sample.", color="warning")
        return

    try:
        content = await event.file.read()
        response = await run.io_bound(upload_file, kind, event.file.name, content, token)
    except (OSError, RequestException):
        ui.notify("Upload failed. Try again shortly.", color="negative")
        return

    if response.ok:
        ui.notify("Writing profile created." if kind == "document" else "Voice sample uploaded.", color="positive")
        return

    try:
        message = response.json()["detail"]
    except (KeyError, ValueError):
        message = f"Upload failed (HTTP {response.status_code})."
    ui.notify(message, color="negative")


async def on_document_upload(event: events.UploadEventArguments):
    await handle_upload(event, "document")


async def on_voice_upload(event: events.UploadEventArguments):
    await handle_upload(event, "voice")


@ui.page("/upload")
def upload_page():

    navbar("Upload Center")

    with ui.column().classes("aurora-content gap-5"):
        ui.label("Upload Center").classes("aurora-title")
        with ui.element("div").classes("aurora-detail-grid w-full gap-4"):
            with ui.card().classes("gap-4 p-5"):
                ui.label("Writing Sample").classes("text-xl font-semibold")
                ui.upload(
                    on_upload=on_document_upload,
                    auto_upload=True,
                ).props("accept=.pdf,.docx,.txt").classes("w-full")

            with ui.card().classes("gap-4 p-5"):
                ui.label("Voice Sample").classes("text-xl font-semibold")
                ui.upload(
                    on_upload=on_voice_upload,
                    auto_upload=True,
                ).props("accept=.wav,.mp3,.m4a").classes("w-full")

