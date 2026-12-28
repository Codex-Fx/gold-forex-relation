# All the CSS and HTML of the dashboard look ("Bullion glass"). app.py calls apply() and footer().
import streamlit as st

CSS = """
<style>
.stApp {
    background: radial-gradient(circle at 80% 10%, #a8791c 0, transparent 38%),
                radial-gradient(circle at 10% 90%, #6b4a12 0, transparent 42%), #17120a;
    background-attachment: fixed;
}
header[data-testid="stHeader"] { background: transparent; }
h1, h2, h3 { color: #ffd873 !important; }
h1 { font-size: 2rem !important; }
.block-container { padding-top: 2.5rem; max-width: 100%; }

/* glass panels */
section[data-testid="stSidebar"], [data-testid="stMetric"], .st-key-live_card, [role="tabpanel"] {
    background: rgba(255,255,255,.08);
    backdrop-filter: blur(16px) saturate(180%);
    -webkit-backdrop-filter: blur(16px) saturate(180%);
    border: 1px solid rgba(255,255,255,.3);
    box-shadow: inset 0 1px 1px rgba(255,255,255,.5), 0 10px 28px rgba(0,0,0,.45);
}
[data-testid="stMetric"] { border-radius: 24px; padding: 14px 16px; height: 100%; }
[data-testid="stMetricValue"] { font-size: 1.6rem; }
[role="tabpanel"] { border-radius: 24px; padding: 20px; margin-top: 12px; }

/* live price: dark readout with a gold frame */
.st-key-live_card { background: #0f0c06; border: 3px solid #c9a24a; border-radius: 24px; padding: 10px; }
.st-key-live_card [data-testid="stMetric"] {
    background: none; border: 0; box-shadow: none; backdrop-filter: none; padding: 0 6px;
}
.st-key-live_card [data-testid="stMetricValue"] { color: #ffc94d; font-family: "Courier New", monospace; }

/* buttons: glass pills, and gold for the main / selected one */
.stElementContainer:has(.stButton), .stButton, .stButton > div, .stButton button { width: 100% !important; }
.stButton button {
    min-height: 44px; border-radius: 999px; color: #fdf3da;
    background: rgba(255,255,255,.09); border: 1px solid rgba(255,255,255,.3);
    box-shadow: inset 0 1px 1px rgba(255,255,255,.5), 0 6px 14px rgba(0,0,0,.35);
}
.stButton button:hover { border-color: #ffd873; color: #ffd873; }
.stButton button[kind="primary"], [data-testid="stBaseButton-primary"] {
    background: linear-gradient(#ffe59a, #d9a520 55%, #b9860f); border: 1px solid #6e4b0c;
    color: #231703 !important; font-weight: 700;
}

/* tabs as pills */
[role="tablist"] { gap: 8px; flex-wrap: wrap; border: 0; }
[role="tab"] {
    height: 44px; padding: 0 20px; border-radius: 999px;
    background: rgba(255,255,255,.09); border: 1px solid rgba(255,255,255,.3);
}
[role="tab"][aria-selected="true"] { background: linear-gradient(#ffe59a, #d9a520 55%, #b9860f); }
[role="tab"][aria-selected="true"] p { color: #231703; font-weight: 700; }
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"],
.react-aria-SelectionIndicator { display: none; }

/* footer */
.site-footer {
    margin: 60px 0 10px; padding: 26px 24px 22px; text-align: center; border-radius: 24px;
    position: relative; overflow: hidden; color: #fdf3da;
    background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.3);
    box-shadow: inset 0 1px 1px rgba(255,255,255,.5), 0 10px 28px rgba(0,0,0,.45);
    animation: footerIn .9s ease both;
}
.site-footer::before {
    content: ""; position: absolute; top: 0; left: 10%; right: 10%; height: 2px;
    background: linear-gradient(90deg, transparent, #ffd873, #d9a520, #ffd873, transparent);
    background-size: 200% 100%; animation: footerShine 6s linear infinite;
    filter: drop-shadow(0 0 8px rgba(255,216,115,.8));
}
.site-footer .id {
    display: inline-block; margin: 4px; padding: 6px 14px; border-radius: 999px;
    font-weight: 600; font-size: .82rem; letter-spacing: .06em;
    background: rgba(255,255,255,.09); border: 1px solid rgba(255,255,255,.3);
    transition: transform .2s ease, border-color .2s ease, box-shadow .2s ease;
}
.site-footer .id:hover { transform: translateY(-3px); border-color: #ffd873; box-shadow: 0 0 18px rgba(255,216,115,.4); }
.site-footer .made { margin-top: 10px; opacity: .85; }
.site-footer .brand { color: #ffd873; font-weight: 800; letter-spacing: .04em; }
.site-footer .small { margin-top: 8px; font-size: .74rem; opacity: .6; line-height: 1.7; }
@keyframes footerIn { from { opacity: 0; transform: translateY(18px); } to { opacity: 1; transform: translateY(0); } }
@keyframes footerShine { to { background-position: 200% center; } }
</style>
"""

FOOTER = """
<div class="site-footer">
  <div><span class="id">2025-AI-217</span><span class="id">2025-AI-201</span><span class="id">2025-AI-219</span></div>
  <div class="made">Designed by <span class="brand">PySquad</span></div>
  <div class="small">
    &copy; 2026 PySquad. All rights reserved.<br>
    Market data: Massive.com &middot; Live gold price: goldapi.dev &middot; Built with Python and Streamlit<br>
    For education only. This is not financial advice.
  </div>
</div>
"""


def apply():
    """Put the CSS on the page. app.py calls this once, near the top."""
    st.markdown(CSS, unsafe_allow_html=True)


def footer():
    """Show the footer. app.py calls this once, at the very end."""
    st.html(FOOTER)