from nicegui import run, ui
from requests.exceptions import RequestException

from frontend.components.navbar import navbar
from frontend.services.api import get_api
from frontend.utils.session import get_token


@ui.page('/analysis')
async def analysis():
    navbar('Style Analysis')
    with ui.column().classes('aurora-content gap-5'):
        ui.label('Style Analysis').classes('aurora-title')

        token = get_token()
        if not token:
            ui.label('Sign in to see your writing profile.').classes('aurora-muted')
            return

        try:
            response = await run.io_bound(get_api, '/upload/document/profile', token)
        except RequestException:
            ui.label('Could not load your writing profile.').classes('aurora-muted')
            return

        if response.status_code == 404:
            ui.link('Upload a writing sample to create your profile.', '/upload')
            return
        if not response.ok:
            message = 'Sign in again to see your writing profile.' if response.status_code == 401 else 'Could not load your writing profile.'
            ui.label(message).classes('aurora-muted')
            return

        profile = response.json()
        if profile.get('style_summary'):
            ui.label(profile['style_summary']).classes('aurora-muted')

        with ui.element('div').classes('aurora-detail-grid w-full gap-4'):
            for title, key in (
                ('Tone', 'tone'),
                ('Formality', 'formality'),
                ('Voice', 'writing_personality'),
                ('Technical level', 'technical_level'),
                ('Sentence style', 'sentence_style'),
                ('Paragraph style', 'paragraph_style'),
            ):
                if value := profile.get(key):
                    with ui.card().classes('gap-2 p-5'):
                        ui.label(title).classes('text-xl font-semibold')
                        ui.label(str(value)).classes('aurora-muted')
