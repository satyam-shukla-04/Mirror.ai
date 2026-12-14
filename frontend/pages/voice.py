from nicegui import run, ui
from requests.exceptions import RequestException

from frontend.components.navbar import navbar

from frontend.services.api import BASE_URL
from frontend.services.voice_service import (
    generate_voice,
    get_voice_history,
    get_reference_voice,
)
from frontend.utils.generation import get_generated_text_id
from frontend.utils.session import get_token


@ui.page("/voice")
async def voice_page():

    navbar("Voice Generation")

    with ui.column().classes("aurora-content gap-6"):

        # ======================================================
        # Header
        # ======================================================

        ui.label("Voice Generation").classes(
            "aurora-title"
        )

        ui.label(
            "Generate natural speech using your cloned voice."
        ).classes(
            "aurora-muted"
        )

        ui.separator()

        # ======================================================
        # Input Card
        # ======================================================

        with ui.card().classes("w-full p-6"):

            ui.label(
                "Enter Custom Text"
            ).classes(
                "text-xl font-semibold"
            )

            ui.label(
                "Leave this empty to automatically use your latest generated text."
            ).classes(
                "aurora-muted text-sm"
            )

            custom_text = ui.textarea(
                placeholder="Type anything you want your cloned voice to speak..."
            ).props("outlined").classes("w-full")

            ui.separator()

            ui.label(
                "Latest Generated Text"
            ).classes(
                "text-lg font-semibold"
            )

            latest_text = ui.label(
                "Latest generated text will be used automatically if the textbox is empty."
            ).classes(
                "aurora-muted"
            )

        # ======================================================
        # Reference Voice
        # ======================================================

        with ui.card().classes("w-full p-6"):

            ui.label(
                "Reference Voice"
            ).classes(
                "text-xl font-semibold"
            )

            ui.label(
                "This is your uploaded voice profile."
            ).classes(
                "aurora-muted text-sm"
            )

            reference_player = ui.audio("").classes("w-full")

        # ======================================================
        # Generated Voice
        # ======================================================

        with ui.card().classes("w-full p-6"):

            ui.label(
                "Generated Voice"
            ).classes(
                "text-xl font-semibold"
            )

            generated_player = ui.audio("").classes("w-full")

            download_link = ui.link(
                "⬇ Download Generated Voice",
                "#",
            )

            download_link.visible = False

        # ======================================================
        # Generate Button
        # ======================================================

        generate_btn = ui.button(
            "Generate Voice",
            icon="graphic_eq",
        ).props("unelevated no-caps").classes("aurora-primary")

        ui.separator()

        # ======================================================
        # History
        # ======================================================

        ui.label(
            "Voice History"
        ).classes(
            "text-2xl font-bold"
        )

        history_column = ui.column().classes(
            "w-full gap-4"
        )

        # ======================================================
        # Helper Functions
        # ======================================================

        def clear_generated():

            generated_player.set_source("")

            download_link.visible = False
            download_link.update()

        async def load_reference_voice():

            try:

                response = await run.io_bound(get_reference_voice, get_token())

                if response.status_code != 200:
                    return

                data = response.json()

                reference_player.set_source(BASE_URL + data["audio_path"])

            except Exception as e:
                print("Failed to load reference voice:", e)

        async def load_history():

            history_column.clear()

            try:
                response = await run.io_bound(get_voice_history, get_token())
            except RequestException:
                with history_column:
                    ui.label("Could not load voice history.").classes("aurora-muted")
                return

            if response.status_code != 200:
                return

            voices = response.json()

            with history_column:

                if not voices:

                    ui.label(
                        "No generated voices available."
                    ).classes(
                        "aurora-muted"
                    )

                    return

                for voice in voices:

                    audio_url = BASE_URL + voice["audio_path"]

                    with ui.card().classes("w-full p-4"):

                        ui.label(
                            f"Generated: {voice['created_at']}"
                        ).classes(
                            "font-semibold"
                        )

                        if voice.get("prompt"):

                            ui.label(
                                f"Prompt: {voice['prompt']}"
                            ).classes(
                                "aurora-muted"
                            )

                        ui.audio(audio_url).classes("w-full")

                        ui.link(
                            "⬇ Download",
                            audio_url,
                        )

        async def handle_generate():
            token = get_token()
            if not token:
                ui.notify("Sign in to generate voice.", color="warning")
                return
            text = (custom_text.value or "").strip()
            generated_text_id = get_generated_text_id() if not text else None
            if not text and generated_text_id is None:
                ui.notify("Generate text first or enter custom text.", color="warning")
                return

            generate_btn.disable()
            ui.notify("Generating voice...", color="primary")
            clear_generated()
            try:
                response = await run.io_bound(
                    generate_voice, generated_text_id, text, token=token,
                )
                if not response.ok:
                    try:
                        message = response.json()["detail"]
                    except (ValueError, KeyError):
                        message = f"Voice generation failed (HTTP {response.status_code})."
                    ui.notify(message, color="negative")
                    return

                audio_url = BASE_URL + response.json()["audio_path"]
                generated_player.set_source(audio_url)
                download_link.set_target(audio_url)
                download_link.visible = True
                await load_history()
                ui.notify("Voice generated successfully.", color="positive")
            except RequestException:
                ui.notify("Voice generation timed out or could not reach the API.", color="negative")
            finally:
                generate_btn.enable()

        generate_btn.on_click(handle_generate)
        if get_token():
            await load_reference_voice()
            await load_history()
