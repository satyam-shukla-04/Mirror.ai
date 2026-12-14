from nicegui import run, ui
from requests.exceptions import RequestException

from frontend.components.navbar import navbar
from frontend.services.api import get_api
from frontend.utils.session import get_token


@ui.page('/dashboard')
async def dashboard():
    navbar('Dashboard')
    token = get_token()
    stats = None
    if token:
        try:
            response = await run.io_bound(get_api, '/dashboard/stats', token)
            if response.ok:
                stats = response.json()
            elif response.status_code == 401:
                token = None
        except RequestException:
            pass

    with ui.column().classes('aurora-content gap-6'):
        with ui.card().classes('aurora-dashboard-hero w-full gap-4 p-5 sm:p-8'):
            ui.label('Welcome to Mirror Persona AI').classes('aurora-title')
            ui.label(
                'Manage your AI persona, generate content and voice, and monitor your progress.'
            ).classes('aurora-muted text-base')

            with ui.row().classes('gap-3 pt-2'):
                ui.button(
                    'Upload Document', icon='upload_file',
                    on_click=lambda: ui.navigate.to('/upload'),
                ).props('unelevated no-caps').classes('aurora-primary')
                ui.button(
                    'Generate Text', icon='auto_awesome',
                    on_click=lambda: ui.navigate.to('/generate'),
                ).props('unelevated no-caps').classes('aurora-secondary')
                ui.button(
                    'Generate Voice', icon='graphic_eq',
                    on_click=lambda: ui.navigate.to('/voice'),
                ).props('unelevated no-caps').classes('aurora-secondary')

        if stats is None:
            ui.label(
                'Sign in to see your activity.' if not token else 'Dashboard data is temporarily unavailable.'
            ).classes('aurora-muted')
            return

        with ui.element('div').classes('aurora-stat-grid w-full gap-4'):
            for icon, title, value in (
                ('description', 'Documents', stats['documents']),
                ('edit_note', 'Generated Texts', stats['generated_texts']),
                ('graphic_eq', 'Generated Voices', stats['generated_voices']),
            ):
                with ui.card().classes('gap-2 p-5'):
                    ui.icon(icon).classes('aurora-mark text-xl').props('aria-hidden=true')
                    ui.label(str(value)).classes('text-3xl font-bold')
                    ui.label(title).classes('aurora-muted')

        with ui.card().classes('gap-3 p-5'):
            ui.label('Persona Status').classes('text-xl font-semibold')
            for name, ready in (
                ('Writing profile', stats['writing_profile']),
                ('Voice profile', stats['voice_profile']),
            ):
                with ui.row().classes('items-center gap-2'):
                    ui.icon('check_circle' if ready else 'pending', color='positive' if ready else 'grey')
                    ui.label(f"{name} is ready" if ready else f"{name} needs a sample")
