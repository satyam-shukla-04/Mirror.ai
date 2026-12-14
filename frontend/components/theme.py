from nicegui import context, ui


WORKSPACE_CSS = """
.aurora-workspace {
  --aurora-text: #f8fafc;
  --aurora-muted: #bbcbe1;
  --aurora-line: rgba(186, 230, 253, .20);
  --aurora-glass: linear-gradient(155deg, rgba(183, 221, 255, .11), rgba(93, 140, 196, .045));
  --aurora-gradient: linear-gradient(94deg, #34f5c5, #38bdf8 58%, #a78bfa);
  color: var(--aurora-text);
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
  background:
    radial-gradient(ellipse at 26% 4%, rgba(45, 255, 196, .17), transparent 39%),
    radial-gradient(ellipse at 66% 0%, rgba(56, 189, 248, .22), transparent 48%),
    radial-gradient(ellipse at 100% 25%, rgba(167, 139, 250, .16), transparent 39%),
    linear-gradient(160deg, #09213a, #071426 52%, #020617);
  background-attachment: fixed;
}
.aurora-workspace .nicegui-content {
  padding: clamp(1rem, 3.5vw, 3rem);
}
.aurora-workspace .aurora-content {
  width: 100%;
  max-width: 76rem;
  min-width: 0;
  margin-inline: auto;
}
.aurora-workspace .aurora-header,
.aurora-workspace .q-drawer.aurora-drawer {
  background: rgba(5, 16, 33, .86);
  color: var(--aurora-text);
  backdrop-filter: blur(18px);
}
.aurora-workspace .aurora-header {
  align-items: center;
  gap: .65rem;
  min-height: 4rem;
  padding: .65rem clamp(1rem, 3vw, 2rem);
  border-bottom: 1px solid var(--aurora-line);
}
.aurora-workspace .q-drawer.aurora-drawer {
  border-right: 1px solid var(--aurora-line);
}
.aurora-brand {
  display: flex;
  align-items: center;
  gap: .75rem;
}
.aurora-mark {
  display: grid;
  place-items: center;
  aspect-ratio: 1;
  width: 2.4rem;
  border: 1px solid rgba(186, 230, 253, .38);
  border-radius: .8rem;
  color: #ecfeff;
  background: linear-gradient(145deg, rgba(45, 255, 196, .34), rgba(167, 139, 250, .34));
  box-shadow: 0 0 20px rgba(45, 255, 196, .16);
}
.aurora-workspace .aurora-nav-link {
  display: flex;
  align-items: center;
  gap: .8rem;
  width: 100%;
  min-height: 2.8rem;
  padding: .6rem .85rem;
  border: 1px solid transparent;
  border-radius: .8rem;
  color: var(--aurora-muted);
  text-decoration: none;
}
.aurora-workspace .aurora-nav-link:hover,
.aurora-workspace .aurora-nav-link[aria-current="page"] {
  border-color: var(--aurora-line);
  background: linear-gradient(100deg, rgba(45, 255, 196, .14), rgba(56, 189, 248, .08));
  color: #ecfeff;
}
.aurora-workspace .aurora-nav-link[aria-current="page"] .q-icon {
  color: #6ee7c8;
}
.aurora-workspace .aurora-title {
  font-size: clamp(1.95rem, 4.2vw, 3.1rem);
  line-height: 1.12;
  font-weight: 800;
  letter-spacing: -.035em;
  background: linear-gradient(92deg, #fff 8%, #a7f3d0 42%, #7dd3fc 72%, #c4b5fd);
  background-clip: text;
  color: transparent;
}
.aurora-workspace .aurora-muted { color: var(--aurora-muted); }
.aurora-workspace .aurora-accent { color: #a7f3d0; }
.aurora-workspace .q-card,
.aurora-workspace .q-uploader,
.aurora-workspace .aurora-result:not(:empty) {
  background: var(--aurora-glass);
  color: var(--aurora-text);
  border: 1px solid var(--aurora-line);
  border-radius: 1.15rem;
  box-shadow: 0 18px 40px rgba(2, 6, 23, .26);
}
.aurora-workspace .aurora-result:not(:empty) { padding: 1rem 1.25rem; }
.aurora-workspace .aurora-result:empty,
.aurora-workspace .aurora-score:empty { display: none; }
.aurora-workspace .q-separator { background: var(--aurora-line); }
.aurora-workspace .q-field--outlined .q-field__control {
  min-height: 3.25rem;
  border-radius: .9rem;
  background: rgba(2, 6, 23, .36);
}
.aurora-workspace .q-field--outlined .q-field__control::before { border-color: var(--aurora-line); }
.aurora-workspace .q-field--focused .q-field__control {
  box-shadow: 0 0 22px rgba(45, 255, 196, .13);
}
.aurora-workspace .q-uploader { overflow: hidden; }
.aurora-workspace .q-uploader__header { background: rgba(20, 53, 78, .9); }
.aurora-workspace .q-uploader__list { background: transparent; }
.aurora-workspace .q-btn.aurora-primary {
  background: var(--aurora-gradient) !important;
  color: #03251d !important;
  border-radius: .8rem;
  font-weight: 750;
  box-shadow: 0 8px 22px rgba(56, 189, 248, .2);
}
.aurora-workspace .q-btn.aurora-secondary {
  background: rgba(105, 178, 219, .1) !important;
  border: 1px solid var(--aurora-line);
  border-radius: .8rem;
  color: #e0f2fe !important;
}
.aurora-workspace :is(.aurora-nav-link, .q-btn):focus-visible {
  outline: 2px solid #6ee7c8;
  outline-offset: 3px;
}
.aurora-stat-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 12rem), 1fr));
}
.aurora-detail-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 19rem), 1fr));
}
.aurora-dashboard-hero {
  background: radial-gradient(ellipse at 95% 5%, rgba(56, 189, 248, .19), transparent 68%),
              var(--aurora-glass) !important;
}
"""


def apply_theme():
    context.client.layout.classes('aurora-workspace')
    ui.add_css(WORKSPACE_CSS)
    ui.dark_mode(True)
    ui.colors(primary='#6ee7c8', secondary='#7dd3fc', accent='#c4b5fd')
