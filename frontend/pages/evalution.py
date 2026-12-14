from nicegui import run, ui
from requests.exceptions import RequestException

from frontend.components.navbar import navbar

from frontend.services.evaluation_service import evaluate_text
from frontend.utils.generation import get_generated_text_id
from frontend.utils.session import get_token


@ui.page("/evaluation")
def evaluation_page():

    navbar("Evaluation")

    with ui.column().classes("aurora-content gap-6"):

        ui.label(
            "Mirror AI Evaluation"
        ).classes(
            "aurora-title"
        )

        ui.label(
            "Evaluate how closely the generated text matches your writing style."
        ).classes(
            "aurora-muted"
        )

        score_label = ui.label("").classes(
            "aurora-score aurora-accent text-5xl font-bold"
        )

        metrics = ui.column().classes("aurora-result w-full gap-2")

        strengths = ui.column().classes("aurora-result w-full gap-1")

        weaknesses = ui.column().classes("aurora-result w-full gap-1")

        suggestions = ui.column().classes("aurora-result w-full gap-1")

        async def run_evaluation():

            generated_text_id = get_generated_text_id()

            if generated_text_id is None:

                ui.notify(
                    "Generate some text first.",
                    color="warning"
                )

                return

            evaluate_button.disable()
            try:
                response = await run.io_bound(evaluate_text, generated_text_id, get_token())
            except RequestException:
                ui.notify("The evaluation request timed out or could not reach the API.", color="negative")
                return
            finally:
                evaluate_button.enable()

            if not response.ok:
                try:
                    message = response.json()["detail"]
                except (ValueError, KeyError):
                    message = "Evaluation failed."

                ui.notify(
                    message,
                    color="negative"
                )

                return

            data = response.json()["evaluation"]

            score_label.set_text(
                f"{data['overall_score']} / 100"
            )

            metrics.clear()

            strengths.clear()

            weaknesses.clear()

            suggestions.clear()

            with metrics:

                ui.label(f"Tone : {data['tone']}")

                ui.label(f"Vocabulary : {data['vocabulary']}")

                ui.label(f"Sentence Structure : {data['sentence_structure']}")

                ui.label(f"Paragraph Flow : {data['paragraph_flow']}")

                ui.label(f"Writing Habits : {data['writing_habits']}")

                ui.label(f"Human Likeness : {data['human_likeness']}")

            with strengths:

                ui.label("Strengths").classes(
                    "text-xl font-bold"
                )

                for item in data["strengths"]:

                    ui.label(f"✓ {item}")

            with weaknesses:

                ui.label("Weaknesses").classes(
                    "text-xl font-bold"
                )

                for item in data["weaknesses"]:

                    ui.label(f"✗ {item}")

            with suggestions:

                ui.label("Suggestions").classes(
                    "text-xl font-bold"
                )

                for item in data["suggestions"]:

                    ui.label(f"• {item}")

            ui.notify(
                "Evaluation completed.",
                color="positive"
            )

        evaluate_button = ui.button(
            "Evaluate",
            icon="analytics",
            on_click=run_evaluation
        ).props("unelevated no-caps").classes("aurora-primary")
