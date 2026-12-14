"""
Mirror AI - Aurora login page.

Drop-in replacement for ``frontend/pages/login.py`` in
satyam-shukla-04/Mirror.ai. The existing authentication flow is kept:
``frontend.services.auth_service.login`` is called with the entered
email/password, success navigates to ``/dashboard`` and the
"Create Account" link goes to ``/register``.

The aurora scene (canvas ribbons, stars, shooting stars, mountains,
keystroke pulse, error storm and success flood) is an original
implementation written for this page.
"""

from nicegui import run, ui

from frontend.services.auth_service import login
from frontend.utils.session import save_token


AURORA_CSS = """
<style>
  html, body {
    margin: 0;
    min-height: 100dvh;
    overflow-x: hidden;
    background:
      radial-gradient(120% 90% at 50% 0%, #123a5c 0%, #071a33 42%, #020617 100%);
    font-family: Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
  }
  .q-page, .q-layout, .q-page-container { background: transparent !important; }
  #mirror-aurora-canvas {
    position: fixed; inset: 0; width: 100%; height: 100%;
    z-index: 0; pointer-events: none;
  }
  .mirror-glow {
    position: fixed; left: -15vw; right: -15vw; top: -18vh; height: 62vh;
    z-index: 0; pointer-events: none; filter: blur(46px); opacity: .75;
    background:
      radial-gradient(45% 70% at 28% 40%, rgba(45,255,196,.55), transparent 70%),
      radial-gradient(42% 66% at 58% 30%, rgba(56,189,248,.50), transparent 70%),
      radial-gradient(40% 62% at 82% 42%, rgba(167,139,250,.48), transparent 70%);
    animation: mirror-drift 14s ease-in-out infinite alternate;
    transition: opacity .6s ease, filter .6s ease;
  }
  @keyframes mirror-drift {
    from { transform: translate3d(-2.5%, 0, 0) skewX(-4deg) scaleY(.96); }
    to   { transform: translate3d(2.5%, 3%, 0) skewX(4deg) scaleY(1.06); }
  }
  body.aurora-error .mirror-glow {
    opacity: .95; filter: blur(38px) hue-rotate(118deg) saturate(1.7);
  }
  body.aurora-success .mirror-glow { opacity: 1; filter: blur(34px) saturate(1.55); }
  .mirror-mountains {
    position: fixed; left: 0; right: 0; bottom: 0; width: 100%;
    height: min(34vh, 320px); z-index: 1; pointer-events: none;
  }
  .mirror-lake {
    position: fixed; left: 0; right: 0; bottom: 0; height: 9vh; z-index: 1;
    pointer-events: none;
    background: linear-gradient(180deg, rgba(125,211,252,.16), rgba(2,6,23,.72));
    backdrop-filter: blur(1px);
  }
  .mirror-vignette {
    position: fixed; inset: 0; z-index: 1; pointer-events: none;
    background: radial-gradient(90% 80% at 50% 42%, transparent 55%, rgba(0,0,0,.5));
  }
</style>
"""


CARD_CSS = """
<style>
  .mirror-wrap {
    position: relative; z-index: 2; min-height: 100dvh; width: 100%;
    display: flex; align-items: center; justify-content: center;
    padding: 24px 16px 12vh; box-sizing: border-box;
  }
  .mirror-card {
    width: min(92vw, 424px); padding: 38px 36px 30px; box-sizing: border-box;
    border-radius: 28px; color: #f8fafc; text-align: center;
    background: linear-gradient(160deg, rgba(255,255,255,.14), rgba(255,255,255,.05));
    border: 1px solid rgba(186,230,253,.38);
    box-shadow: 0 24px 70px rgba(0,0,0,.48), 0 0 0 1px rgba(255,255,255,.05) inset,
                0 0 46px rgba(45,255,196,.14);
    backdrop-filter: blur(22px) saturate(1.45);
    -webkit-backdrop-filter: blur(22px) saturate(1.45);
    animation: mirror-form-in 1.05s cubic-bezier(.2,.8,.2,1) both;
    transition: box-shadow .55s ease, border-color .55s ease;
  }
  @keyframes mirror-form-in {
    from { opacity: 0; transform: translateY(26px) scale(.975); filter: blur(10px); }
    to   { opacity: 1; transform: none; filter: blur(0); }
  }
  body.aurora-error .mirror-card {
    border-color: rgba(248,113,113,.75);
    box-shadow: 0 24px 70px rgba(0,0,0,.5), 0 0 52px rgba(239,68,68,.38);
    animation: mirror-shake .45s ease-in-out;
  }
  @keyframes mirror-shake {
    0%,100% { transform: translateX(0); } 20% { transform: translateX(-9px); }
    40% { transform: translateX(8px); } 60% { transform: translateX(-6px); }
    80% { transform: translateX(5px); }
  }
  body.aurora-success .mirror-card {
    border-color: rgba(110,255,214,.9);
    box-shadow: 0 24px 80px rgba(0,0,0,.45), 0 0 90px rgba(45,255,196,.55);
  }
  .mirror-logo {
    width: 58px; height: 58px; margin: 0 auto 14px; border-radius: 19px;
    display: flex; align-items: center; justify-content: center;
    font-size: 29px; color: #ecfeff;
    background: linear-gradient(145deg, rgba(45,255,196,.34), rgba(56,189,248,.24), rgba(167,139,250,.34));
    border: 1px solid rgba(255,255,255,.38);
    box-shadow: 0 10px 32px rgba(45,255,196,.25);
  }
  .mirror-title {
    margin: 0; font-size: clamp(2.15rem, 8vw, 2.75rem); line-height: 1.05;
    font-weight: 800; letter-spacing: -.035em;
    background: linear-gradient(92deg, #fff 8%, #a7f3d0 42%, #7dd3fc 72%, #c4b5fd);
    -webkit-background-clip: text; background-clip: text; color: transparent;
  }
  .mirror-subtitle { margin-top: 9px; color: rgba(226,232,240,.82); font-size: .96rem; }
  .mirror-status { min-height: 1.35rem; margin-top: 10px; font-size: .9rem; color: #a7f3d0; }
  .mirror-input { width: 100%; margin-top: 14px; }
  .mirror-input .q-field__control {
    min-height: 56px; border-radius: 15px; color: #fff;
    background: rgba(2,6,23,.34); transition: box-shadow .25s ease, background .25s ease;
  }
  .mirror-input .q-field__control:hover { background: rgba(2,6,23,.46); }
  .mirror-input.q-field--focused .q-field__control {
    box-shadow: 0 0 0 1px rgba(110,255,214,.75), 0 0 24px rgba(45,255,196,.22);
  }
  .mirror-input .q-field__label, .mirror-input .q-field__marginal { color: rgba(226,232,240,.78); }
  .mirror-input .q-field__native { color: #fff; caret-color: #6ee7c8; }
  .mirror-button {
    width: 100%; min-height: 54px; margin-top: 20px; border-radius: 15px;
    font-size: 1rem; font-weight: 750; letter-spacing: .01em; color: #03251d !important;
    background: linear-gradient(92deg, #34f5c5, #38bdf8 58%, #a78bfa) !important;
    box-shadow: 0 14px 34px rgba(56,189,248,.30);
    transition: transform .2s ease, box-shadow .2s ease, filter .2s ease;
  }
  .mirror-button:hover { transform: translateY(-2px); filter: brightness(1.07);
    box-shadow: 0 18px 42px rgba(45,255,196,.36); }
  .mirror-register { display: inline-block; margin-top: 19px; color: #bae6fd !important;
    font-weight: 650; text-decoration: none; }
  .mirror-register:hover { color: #fff !important; text-decoration: underline; }
  @media (max-width: 480px) {
    .mirror-wrap { padding: 16px 12px 10vh; }
    .mirror-card { padding: 30px 22px 25px; border-radius: 24px; }
  }
  @media (prefers-reduced-motion: reduce) {
    .mirror-glow, .mirror-card { animation: none !important; }
  }
</style>
"""


AURORA_JS = """
<script>
(() => {
  const canvas = document.getElementById('mirror-aurora-canvas');
  if (!canvas || canvas.dataset.ready) return;
  canvas.dataset.ready = '1';
  const ctx = canvas.getContext('2d');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let w = 0, h = 0, stars = [], meteors = [], pulse = 0, t = Math.random() * 100;

  function resize() {
    const dpr = Math.min(devicePixelRatio || 1, 2);
    w = innerWidth; h = innerHeight;
    canvas.width = w * dpr; canvas.height = h * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    stars = Array.from({length: Math.min(240, w / 5)}, () => ({
      x: Math.random() * w, y: Math.random() * h * .78,
      r: Math.random() * 1.35 + .25, p: Math.random() * 6.28
    }));
  }
  addEventListener('resize', resize); resize();

  window.mirrorAuroraPulse = () => { pulse = 1; };
  const bindInputs = () => document.querySelectorAll('.mirror-input input')
    .forEach(el => { if (!el.dataset.pulse) {
      el.dataset.pulse = '1';
      el.addEventListener('input', () => { pulse = Math.min(1.25, pulse + .55); });
    }});
  bindInputs(); new MutationObserver(bindInputs).observe(document.body, {childList: true, subtree: true});

  function ribbon(base, amp, hue, alpha, speed, width) {
    const grad = ctx.createLinearGradient(0, base - width, 0, base + width * 2.4);
    grad.addColorStop(0, `hsla(${hue}, 100%, 72%, 0)`);
    grad.addColorStop(.38, `hsla(${hue}, 100%, 68%, ${alpha})`);
    grad.addColorStop(1, `hsla(${hue + 45}, 100%, 62%, 0)`);
    ctx.beginPath();
    for (let x = -40; x <= w + 40; x += 14) {
      const y = base + Math.sin(x * .0042 + t * speed) * amp
              + Math.sin(x * .011 - t * speed * 1.7) * amp * .34;
      x === -40 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
    }
    ctx.lineTo(w + 40, base + width * 2.6); ctx.lineTo(-40, base + width * 2.6);
    ctx.closePath(); ctx.fillStyle = grad; ctx.fill();
  }


  function frame() {
    t += reduced ? 0 : .0085; pulse *= .955;
    const error = document.body.classList.contains('aurora-error');
    const success = document.body.classList.contains('aurora-success');
    const boost = 1 + pulse * .85 + (success ? .9 : 0);
    ctx.clearRect(0, 0, w, h);
    for (const s of stars) {
      ctx.globalAlpha = .35 + .55 * Math.abs(Math.sin(t * 1.6 + s.p));
      ctx.fillStyle = '#e0f2fe'; ctx.beginPath(); ctx.arc(s.x, s.y, s.r, 0, 6.29); ctx.fill();
    }
    ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'screen';
    if (error) {
      ribbon(h * .20, 34, 356, .42, 2.6, 92);
      ribbon(h * .30, 26, 18, .30, 3.4, 76);
      ribbon(h * .13, 22, 330, .26, 2.1, 64);
    } else {
      ribbon(h * .18, 30 * boost, 158, .34 * boost, .85, 96);
      ribbon(h * .27, 24 * boost, 196, .27 * boost, 1.18, 82);
      ribbon(h * .11, 20 * boost, 266, .22 * boost, .66, 68);
      ribbon(h * .36, 18 * boost, 174, .15 * boost, 1.45, 58);
    }
    ctx.globalCompositeOperation = 'source-over';
    if (!reduced && Math.random() < .006 && meteors.length < 2)
      meteors.push({x: w * (.25 + Math.random() * .7), y: h * Math.random() * .28, v: 7 + Math.random() * 5});
    meteors = meteors.filter(m => m.x > -120 && m.y < h * .75);
    for (const m of meteors) {
      const g = ctx.createLinearGradient(m.x, m.y, m.x + 92, m.y - 42);
      g.addColorStop(0, 'rgba(255,255,255,.95)'); g.addColorStop(1, 'rgba(125,211,252,0)');
      ctx.strokeStyle = g; ctx.lineWidth = 2; ctx.beginPath();
      ctx.moveTo(m.x, m.y); ctx.lineTo(m.x + 92, m.y - 42); ctx.stroke();
      m.x -= m.v; m.y += m.v * .46;
    }
    if (!reduced) requestAnimationFrame(frame);
  }
  frame();
})();
</script>
"""

MOUNTAINS_SVG = """
<svg class="mirror-mountains" viewBox="0 0 1440 360" preserveAspectRatio="none" aria-hidden="true">
  <path fill="#0b2440" opacity=".88" d="M0 360 L0 238 L150 132 L285 224 L430 92 L575 218 L720 126 L875 238 L1020 104 L1175 226 L1310 148 L1440 232 L1440 360 Z"/>
  <path fill="#e0f2fe" opacity=".78" d="M430 92 L468 126 L444 132 L428 116 L408 130 Z M1020 104 L1056 136 L1032 142 L1018 126 L998 140 Z M150 132 L180 158 L158 164 L146 150 L130 160 Z"/>
  <path fill="#041426" d="M0 360 L0 292 L190 198 L350 292 L540 176 L735 300 L925 196 L1110 302 L1280 218 L1440 296 L1440 360 Z"/>
</svg>
<div class="mirror-lake"></div><div class="mirror-vignette"></div>
"""



@ui.page("/")
def login_page():
    ui.add_head_html(AURORA_CSS + CARD_CSS)
    ui.add_body_html(
        '<canvas id="mirror-aurora-canvas"></canvas>'
        '<div class="mirror-glow"></div>' + MOUNTAINS_SVG + AURORA_JS
    )

    def set_scene(state: str) -> None:
        ui.run_javascript(
            "document.body.classList.remove('aurora-error', 'aurora-success');"
            + (f"document.body.classList.add('{state}');" if state else "")
        )

    with ui.element("main").classes("mirror-wrap"):
        with ui.element("section").classes("mirror-card"):
            ui.html('<div class="mirror-logo">◐</div>')
            ui.label("Mirror AI").classes("mirror-title")
            ui.label("AI Personality & Communication Cloning").classes(
                "mirror-subtitle"
            )
            status = ui.label("Welcome back").classes("mirror-status")

            email = (
                ui.input("Email")
                .props("outlined dark autocomplete=email")
                .classes("mirror-input")
            )
            with email.add_slot("prepend"):
                ui.icon("mail").classes("text-cyan-100")

            password = (
                ui.input(
                    "Password",
                    password=True,
                    password_toggle_button=True,
                )
                .props("outlined dark autocomplete=current-password")
                .classes("mirror-input")
            )
            with password.add_slot("prepend"):
                ui.icon("lock").classes("text-cyan-100")


            def fail(message: str) -> None:
                status.set_text(message)
                status.style("color: #fca5a5")
                set_scene("aurora-error")
                ui.notify(message, color="negative")
                ui.timer(1.7, lambda: set_scene(""), once=True)

            async def login_user() -> None:
                if not email.value or not password.value:
                    fail("Please enter email and password.")
                    return

                try:
                    result = await run.io_bound(login, email.value.strip(), password.value)
                except Exception:
                    fail("Unable to connect. Please try again.")
                    return

                if result is None:
                    fail("Invalid email or password.")
                    return

                save_token(result["access_token"])
                set_scene("aurora-success")
                status.set_text("Welcome to Mirror AI")
                status.style("color: #a7f3d0")
                ui.notify("Login successful!", color="positive")
                # Brief aurora flood before entering the dashboard.
                ui.timer(0.95, lambda: ui.navigate.to("/dashboard"), once=True)

            email.on("keydown.enter", login_user)
            password.on("keydown.enter", login_user)

            ui.button("Login", on_click=login_user).props(
                "unelevated no-caps"
            ).classes("mirror-button")

            ui.link("Create Account", "/register").classes("mirror-register")
