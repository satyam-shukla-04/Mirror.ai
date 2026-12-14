from nicegui import run, ui
from requests.exceptions import RequestException

from frontend.components.navbar import navbar

from frontend.services.generate_service import generate_text
from frontend.services.voice_service import generate_voice
from frontend.services.api import BASE_URL
from frontend.utils.session import get_token

from frontend.utils.generation import (
    save_generated_text_id,
    get_generated_text_id
)


@ui.page("/generate")
def generate_page():

    navbar("Mirror AI Studio")

    with ui.column().classes("aurora-content gap-5"):

        ui.label(
            "Mirror AI Studio"
        ).classes(
            "aurora-title"
        )

        ui.label(
            "Generate personalized content in your own writing style and instantly convert it into your cloned voice."
        ).classes(
            "aurora-muted"
        )

        prompt_input = ui.textarea(
            label="Enter Prompt"
        ).props(
            "outlined"
        ).classes(
            "w-full h-40"
        )

        output_box = ui.textarea(
            label="Generated Content"
        ).props(
            "outlined readonly autogrow"
        ).classes(
            "w-full min-h-[400px]"
        )

        audio_player = ui.audio("").classes("w-full")

        download_link = ui.link(
            "⬇ Download Voice",
            "#"
        )

        download_link.visible = False

        # --------------------------
        # Generate Text
        # --------------------------

        async def handle_generate():

            prompt = (prompt_input.value or "").strip()
            if not prompt:

                ui.notify(
                    "Please enter a prompt.",
                    color="warning"
                )
                return

            generate_button.disable()

            output_box.set_value(
                "Generating content..."
            )

            try:

                response = await run.io_bound(generate_text, prompt, get_token())

                if response.status_code == 200:

                    data = response.json()

                    save_generated_text_id(
                        data["generated_text_id"]
                    )

                    output_box.set_value(
                        data["generated_text"]
                    )

                    ui.notify(
                        "Content generated successfully.",
                        color="positive"
                    )

                else:

                    if response.status_code == 401:
                        message = "Sign in again to generate text."
                    else:
                        try:
                            message = response.json()["detail"]
                        except (ValueError, KeyError):
                            message = f"Text generation failed (HTTP {response.status_code})."

                    output_box.set_value("")

                    ui.notify(
                        message,
                        color="negative"
                    )

            except RequestException:

                output_box.set_value("")

                ui.notify(
                    "The backend did not respond. Try again shortly.",
                    color="negative"
                )

            finally:

                generate_button.enable()

        # --------------------------
        # Generate Voice
        # --------------------------

        async def handle_generate_voice():

            generated_text_id = get_generated_text_id()

            if generated_text_id is None:

                ui.notify(
                    "Generate text first.",
                    color="warning"
                )
                return

            voice_button.disable()

            try:

                response = await run.io_bound(
                    generate_voice, generated_text_id, token=get_token()
                )

                if response.status_code == 200:

                    data = response.json()

                    audio_url = BASE_URL + data["audio_path"]

                    audio_player.set_source(
                        audio_url
                    )

                    download_link.set_target(
                        audio_url
                    )

                    download_link.visible = True

                    ui.notify(
                        "Voice generated successfully.",
                        color="positive"
                    )

                else:

                    try:
                        message = response.json()["detail"]
                    except Exception:
                        message = response.text

                    ui.notify(
                        message,
                        color="negative"
                    )

            except Exception as e:

                ui.notify(
                    str(e),
                    color="negative"
                )

            finally:

                voice_button.enable()

        # --------------------------
        # Buttons
        # --------------------------

        with ui.row().classes("gap-3"):

            generate_button = ui.button(
                "Generate",
                icon="auto_awesome",
                on_click=handle_generate
            ).props("unelevated no-caps").classes("aurora-primary")

            voice_button = ui.button(
                "Generate Voice",
                icon="graphic_eq",
                on_click=handle_generate_voice
            ).props("unelevated no-caps").classes("aurora-secondary")

            ui.button(
                "Copy",
                icon="content_copy",
                on_click=lambda: ui.run_javascript(
                    f'navigator.clipboard.writeText({repr(output_box.value)})'
                )
            ).props("unelevated no-caps").classes("aurora-secondary")

            ui.button(
                "Clear",
                icon="delete",
                on_click=lambda: (
                    prompt_input.set_value(""),
                    output_box.set_value(""),
                    audio_player.set_source(""),
                    setattr(download_link, "visible", False)
                )
            ).props("unelevated no-caps").classes("aurora-secondary")
