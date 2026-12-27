# Look and feel of the dashboard (CSS only). app.py calls style.apply(dark) and style.footer().
# Everything here is decoration: no data, no calculations.
import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #05070d;
    --glass: rgba(255, 255, 255, 0.04);
    --glass-border: rgba(255, 255, 255, 0.09);
    --gold: #ffc53d;
    --teal: #2dd4bf;
    --violet: #a78bfa;
    --rose: #ff6b72;
}

/* ---------- page background: dark base + soft coloured lights + faint grid ---------- */
.stApp {
    background: var(--bg);
    font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif;
}
.stApp::before {                      /* the moving lights */
    content: "";
    position: fixed; inset: -20%;
    z-index: 0; pointer-events: none;
    background:
        radial-gradient(40% 35% at 15% 10%, rgba(167, 139, 250, 0.20), transparent 70%),
        radial-gradient(35% 30% at 85% 15%, rgba(45, 212, 191, 0.16), transparent 70%),
        radial-gradient(40% 35% at 70% 95%, rgba(255, 197, 61, 0.13), transparent 70%);
    animation: drift 18s ease-in-out infinite alternate;
}
.stApp::after {                       /* faint grid that fades out towards the edges */
    content: "";
    position: fixed; inset: 0;
    z-index: 0; pointer-events: none;
    background-image:
        linear-gradient(rgba(255, 255, 255, 0.035) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255, 255, 255, 0.035) 1px, transparent 1px);
    background-size: 56px 56px;
    -webkit-mask-image: radial-gradient(ellipse at 50% 0%, #000 0%, transparent 75%);
    mask-image: radial-gradient(ellipse at 50% 0%, #000 0%, transparent 75%);
}
[data-testid="stHeader"] { background: transparent; }
[data-testid="stMain"], [data-testid="stSidebar"] { position: relative; z-index: 1; }

@keyframes drift {
    from { transform: translate3d(-2%, -1%, 0) scale(1); }
    to   { transform: translate3d(3%, 2%, 0) scale(1.08); }
}

/* ---------- title ---------- */
.stApp h1 {
    font-weight: 800;
    letter-spacing: -0.02em;
    background: linear-gradient(100deg, #ffffff 10%, var(--gold) 40%, var(--teal) 70%, #ffffff 95%);
    background-size: 220% auto;
    -webkit-background-clip: text; background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: shine 7s linear infinite, fadeUp 0.8s ease both;
}
@keyframes shine { to { background-position: 220% center; } }

/* ---------- animations for page content ---------- */
@keyframes fadeUp {
    from { opacity: 0; transform: translateY(18px); }
    to   { opacity: 1; transform: translateY(0); }
}
[data-testid="stMain"] .stElementContainer,
[data-testid="stMain"] [data-testid="stTabs"] {
    animation: fadeUp 0.7s ease both;
}

/* ---------- metric tiles: glass cards that glow on hover ---------- */
[data-testid="stMetric"] {
    background: var(--glass);
    border: 1px solid var(--glass-border);
    border-radius: 18px;
    padding: 18px 20px;
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.35);
    transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
}
[data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    border-color: rgba(255, 197, 61, 0.55);
    box-shadow: 0 0 0 1px rgba(255, 197, 61, 0.25), 0 12px 40px rgba(255, 197, 61, 0.16);
}
[data-testid="stMetricValue"] { font-weight: 700; letter-spacing: -0.01em; }
[data-testid="stMetricLabel"] { opacity: 0.75; text-transform: uppercase; font-size: 0.72rem; letter-spacing: 0.08em; }

/* ---------- tabs (role="tab" works in old and new Streamlit versions) ---------- */
[role="tablist"] {
    gap: 6px;
    background: var(--glass);
    border: 1px solid var(--glass-border);
    border-radius: 14px;
    padding: 5px;
    width: fit-content;
    box-shadow: none;
}
[role="tab"] {
    border-radius: 10px;
    padding: 8px 18px;
    transition: background 0.2s ease, color 0.2s ease, box-shadow 0.2s ease;
}
[role="tab"]:hover { background: rgba(255, 255, 255, 0.06); }
[role="tab"][aria-selected="true"] {
    background: linear-gradient(135deg, rgba(255, 197, 61, 0.22), rgba(45, 212, 191, 0.16));
    box-shadow: 0 0 18px rgba(255, 197, 61, 0.25);
    color: #ffffff;
}
[role="tab"][aria-selected="true"] p { color: #ffffff; font-weight: 600; }
/* hide the default red underline and the grey line under the tabs */
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"],
.react-aria-SelectionIndicator { display: none !important; }
[data-testid="stTabs"] [role="tablist"]::after, [data-testid="stTabs"] [role="tablist"]::before { display: none; }

/* ---------- charts and tables: rounded glass panels ---------- */
[data-testid="stImage"] img, [data-testid="stPyplot"] img {
    border-radius: 18px;
    border: 1px solid var(--glass-border);
    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.45);
    transition: box-shadow 0.3s ease, border-color 0.3s ease;
}
[data-testid="stImage"] img:hover, [data-testid="stPyplot"] img:hover {
    border-color: rgba(45, 212, 191, 0.45);
    box-shadow: 0 0 0 1px rgba(45, 212, 191, 0.2), 0 14px 50px rgba(45, 212, 191, 0.14);
}
[data-testid="stDataFrame"] {
    border: 1px solid var(--glass-border);
    border-radius: 14px;
    overflow: hidden;
}

/* ---------- sidebar ---------- */
[data-testid="stSidebar"] {
    background: rgba(8, 11, 20, 0.78);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border-right: 1px solid var(--glass-border);
    box-shadow: 8px 0 40px rgba(167, 139, 250, 0.07);
}
.stButton > button {
    background: var(--glass);
    border: 1px solid var(--glass-border);
    border-radius: 12px;
    transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}
.stButton > button:hover {
    transform: translateY(-2px);
    border-color: rgba(167, 139, 250, 0.7);
    box-shadow: 0 0 20px rgba(167, 139, 250, 0.35);
}

/* ---------- loading: top bar while the script runs + the first-load splash ---------- */
[data-testid="stAppViewContainer"]::before {
    content: "";
    position: fixed; top: 0; left: 0; right: 0; height: 3px;
    z-index: 100000;
    background: linear-gradient(90deg, transparent, var(--gold), var(--teal), var(--violet), transparent);
    background-size: 50% 100%;
    background-repeat: no-repeat;
    opacity: 0;
    transition: opacity 0.25s ease;
}
.stApp[data-test-script-state="running"] [data-testid="stAppViewContainer"]::before {
    opacity: 1;
    animation: sweep 1.1s ease-in-out infinite;
}
@keyframes sweep {
    from { background-position: -60% 0; }
    to   { background-position: 160% 0; }
}
[data-testid="stStatusWidget"] { opacity: 0.8; }

.splash {
    position: fixed; inset: 0; z-index: 999999;
    display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 22px;
    background: radial-gradient(60% 50% at 50% 40%, #101528 0%, #05070d 70%);
    animation: splashOut 0.7s ease 1.8s forwards;
    pointer-events: none;
}
.splash .ring {
    width: 74px; height: 74px; border-radius: 50%;
    border: 3px solid rgba(255, 255, 255, 0.08);
    border-top-color: var(--gold);
    border-right-color: var(--teal);
    box-shadow: 0 0 40px rgba(255, 197, 61, 0.35);
    animation: spin 0.9s linear infinite;
}
.splash .name {
    font-weight: 700; letter-spacing: 0.3em; font-size: 0.8rem; text-transform: uppercase;
    color: rgba(255, 255, 255, 0.75);
    animation: pulse 1.4s ease-in-out infinite;
}
.splash .bar {
    width: 180px; height: 3px; border-radius: 3px; overflow: hidden; background: rgba(255, 255, 255, 0.08);
}
.splash .bar::after {
    content: ""; display: block; height: 100%; width: 100%;
    background: linear-gradient(90deg, var(--gold), var(--teal), var(--violet));
    transform: translateX(-100%);
    animation: fill 1.7s ease forwards;
}
@keyframes spin { to { transform: rotate(360deg); } }
@keyframes pulse { 50% { opacity: 0.35; } }
@keyframes fill { to { transform: translateX(0); } }
@keyframes splashOut { to { opacity: 0; visibility: hidden; } }

/* ---------- footer ---------- */
.site-footer {
    margin: 70px 0 10px;
    padding: 28px 24px 22px;
    text-align: center;
    border: 1px solid var(--glass-border);
    border-radius: 22px;
    background: linear-gradient(180deg, rgba(255, 255, 255, 0.05), rgba(255, 255, 255, 0.015));
    position: relative; overflow: hidden;
    animation: fadeUp 0.9s ease both;
}
.site-footer::before {                /* glowing line on the top edge */
    content: "";
    position: absolute; top: 0; left: 10%; right: 10%; height: 2px;
    background: linear-gradient(90deg, transparent, var(--gold), var(--teal), var(--violet), transparent);
    background-size: 200% 100%;
    animation: shine 6s linear infinite;
    filter: drop-shadow(0 0 8px rgba(255, 197, 61, 0.8));
}
.site-footer .ids {
    display: flex; flex-wrap: wrap; justify-content: center; gap: 10px; margin-bottom: 16px;
}
.site-footer .id {
    font-size: 0.82rem; font-weight: 600; letter-spacing: 0.06em;
    padding: 6px 14px; border-radius: 999px;
    color: rgba(255, 255, 255, 0.85);
    background: var(--glass); border: 1px solid var(--glass-border);
    transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}
.site-footer .id:hover {
    transform: translateY(-3px);
    border-color: rgba(45, 212, 191, 0.6);
    box-shadow: 0 0 18px rgba(45, 212, 191, 0.35);
}
.site-footer .made { font-size: 0.95rem; color: rgba(255, 255, 255, 0.7); }
.site-footer .brand {
    font-weight: 800; letter-spacing: 0.04em;
    background: linear-gradient(100deg, var(--gold), var(--teal), var(--violet));
    -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent;
}
.site-footer .small { margin-top: 8px; font-size: 0.74rem; color: rgba(255, 255, 255, 0.45); line-height: 1.7; }

@media (prefers-reduced-motion: reduce) {
    * { animation-duration: 0.01ms !important; animation-iteration-count: 1 !important; transition: none !important; }
    .splash { display: none; }
}
</style>
"""

SPLASH = """
<div class="splash">
    <div class="ring"></div>
    <div class="name">Loading dashboard</div>
    <div class="bar"></div>
</div>
"""

FOOTER = """
<div class="site-footer">
    <div class="ids">
        <span class="id">2025-AI-217</span>
        <span class="id">2025-AI-201</span>
        <span class="id">2025-AI-219</span>
    </div>
    <div class="made">Designed by <span class="brand">PySquad</span></div>
    <div class="small">
        &copy; 2026 PySquad. All rights reserved.<br>
        Market data: Massive.com &middot; Live gold price: goldapi.dev &middot; Built with Python and Streamlit<br>
        For education only. This is not financial advice.
    </div>
</div>
"""


def apply(dark):
    """The premium look is made for the dark theme, so it is only switched on in dark mode."""
    if dark:
        st.html(CSS + SPLASH)


def footer(dark):
    if dark:
        st.html(FOOTER)
    else:
        st.caption("2025-AI-217 · 2025-AI-201 · 2025-AI-219  |  Designed by PySquad  |  © 2026 PySquad. All rights reserved.")
