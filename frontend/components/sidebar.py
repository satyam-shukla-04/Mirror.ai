from nicegui import context, ui


NAV_ITEMS = (
    ('Dashboard', '/dashboard', 'dashboard'),
    ('Upload', '/upload', 'upload'),
    ('Analytics', '/analysis', 'analytics'),
    ('Generate', '/generate', 'edit'),
    ('Voice', '/voice', 'mic'),
    ('Evaluation', '/evaluation', 'grading'),
)


def sidebar():
    active_path = context.client.page.path
    drawer = ui.left_drawer().props('width=232').classes('aurora-drawer')
    with drawer:
        with ui.element('nav').props('aria-label="Workspace"').classes('flex flex-col gap-2 p-4'):
            with ui.row().classes('aurora-brand mb-3 px-2 py-1'):
                ui.label('◐').classes('aurora-mark text-xl').props('aria-hidden=true')
                ui.label('Mirror AI').classes('text-xl font-bold')

            for title, path, icon in NAV_ITEMS:
                link = ui.link(target=path).classes('aurora-nav-link')
                if path == active_path:
                    link.props('aria-current=page')
                with link:
                    ui.icon(icon).classes('text-xl').props('aria-hidden=true')
                    ui.label(title)

    return drawer
