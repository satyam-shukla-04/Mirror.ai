from nicegui import ui

from frontend.components.sidebar import sidebar
from frontend.components.theme import apply_theme


def navbar(title):
    apply_theme()
    drawer = sidebar()

    with ui.header().classes('aurora-header'):
        ui.button(icon='menu', on_click=drawer.toggle).props(
            'flat round aria-label="Toggle navigation"'
        )
        ui.label(title).classes('text-base font-semibold')
