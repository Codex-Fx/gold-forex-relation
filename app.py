# Streamlit dashboard. Run with:  python -m streamlit run app.py
import io
import os

import matplotlib.pyplot as plt
import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="Gold vs FX dashboard", layout="wide")

# On Streamlit Cloud the keys are stored in "Secrets". Copy them to environment variables
# BEFORE importing config. On your own computer the .env file is used instead.
try:
    for key in ["MASSIVE_API_KEY", "GOLD_API_KEY"]:
        if key in st.secrets:
            os.environ[key] = st.secrets[key]
except Exception:
    pass

import analysis  # noqa: E402
import config  # noqa: E402
import etl  # noqa: E402
import plots  # noqa: E402

# ---------------- look: "Bullion glass" ----------------
# The page is always dark. The base colours are also set in .streamlit/config.toml.
plots.set_theme("Dark")

TEXT, TITLE, GRID = "#fdf3da", "#ffd873", (1.0, 0.85, 0.45, 0.25)

STYLE = """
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
</style>
"""
st.markdown(STYLE, unsafe_allow_html=True)


DECIMALS = {"XAUUSD": 3, "AUDUSD": 5, "USDJPY": 3, "DXY": 3}


# ---------------- helpers ----------------
@st.cache_data(show_spinner="Loading data...")
def get_data(file_time):
    """file_time is the time the CSV was last changed. A new CSV -> new time -> data is read again."""
    prices = analysis.load_prices()
    return analysis.prepare(prices), analysis.dropped_days(prices)


@st.cache_data(ttl=60, show_spinner=False)   # one API call per minute for ALL visitors
def get_live_gold():
    url = "https://goldapi.dev/api/v1/price/XAU/USD"
    headers = {"X-API-Key": os.getenv("GOLD_API_KEY", "")}
    answer = requests.get(url, headers=headers, timeout=10)
    answer.raise_for_status()
    data = answer.json()
    return float(data["price"]), data["updatedAt"]


@st.fragment(run_every=60)   # only this small part refreshes by itself every 60 seconds
def show_live_gold(last_close, last_date):
    try:
        price, updated = get_live_gold()
        st.metric("XAUUSD live price", f"{price:,.2f}")
        st.caption(f"Source update time: {updated}")
    except Exception:
        st.metric("XAUUSD (last close)", f"{last_close:,.2f}")
        st.caption(f"Live price is not available right now. Showing the Massive close of {last_date}.")


def show_figure(figure):
    """Make a matplotlib chart see-through, with gold-tinted axes, so it sits on the glass panel."""
    figure.patch.set_alpha(0)
    if figure._suptitle is not None:
        figure._suptitle.set_color(TITLE)
    for axes in figure.axes:
        axes.patch.set_alpha(0)
        axes.tick_params(which="both", colors=TEXT)
        for label in (axes.xaxis.label, axes.yaxis.label):
            label.set_color(TEXT)
        for title in (axes.title, axes._left_title, axes._right_title):
            title.set_color(TITLE)
        for spine in axes.spines.values():
            spine.set_color(GRID)
        for line in axes.get_xgridlines() + axes.get_ygridlines():
            line.set_color(TITLE)
            line.set_alpha(0.18)
        legend = axes.get_legend()
        if legend is not None:
            legend.get_frame().set_alpha(0)
            for text in legend.get_texts():
                text.set_color(TEXT)
    picture = io.BytesIO()
    figure.savefig(picture, format="png", transparent=True, dpi=200, bbox_inches="tight")
    plt.close(figure)
    st.image(picture, width="stretch")


def read_last_run():
    if config.LAST_RUN_CSV.exists():
        return pd.read_csv(config.LAST_RUN_CSV).iloc[0]
    return None


# ---------------- sidebar: data updates ----------------
st.sidebar.header("Data updates")
if st.sidebar.button("Update now", type="primary"):
    with st.spinner("Downloading from Massive. This takes about 2 minutes..."):
        try:
            result = etl.run_update()
            get_data.clear()
            if result["status"] != "OK":
                st.sidebar.error("Last update: " + result["status"])
        except Exception as error:
            st.sidebar.error(f"Update failed: {error}")

last_run = read_last_run()
if last_run is None:
    st.sidebar.caption("No update recorded yet.")
elif last_run["status"] == "OK":
    st.sidebar.caption(f"Last update at {last_run['ran_at']} UTC. The GitHub Action updates daily.")
else:
    st.sidebar.error("Last update: " + str(last_run["status"]))

# ---------------- load the data ----------------
if not config.PRICES_CSV.exists():
    st.warning("There is no data yet. Run  python etl.py  on your computer, or click 'Update now' in the sidebar.")
    st.stop()

data, dropped = get_data(config.PRICES_CSV.stat().st_mtime)


# ---------------- sidebar: filters ----------------
st.sidebar.header("Filters")
first_day = data.index.min().date()
last_day = data.index.max().date()

# quick range buttons: each one sets the date range below
RANGES = {
    "7 days": pd.DateOffset(days=7),
    "1 month": pd.DateOffset(months=1),
    "3 months": pd.DateOffset(months=3),
    "6 months": pd.DateOffset(months=6),
    "12 months": pd.DateOffset(months=12),
    "Whole history": None,
}


def set_range(offset, first_day, last_day):
    if offset is None:
        start = first_day
    else:
        start = max(first_day, (pd.Timestamp(last_day) - offset).date())
    st.session_state["date_range"] = (start, last_day)


# when new data arrives (the last day changes), go back to the whole history
if st.session_state.get("last_seen_day") != last_day:
    st.session_state["last_seen_day"] = last_day
    st.session_state["date_range"] = (first_day, last_day)

# the button that matches the selected dates is shown in gold
def range_start(offset):
    if offset is None:
        return first_day
    return max(first_day, (pd.Timestamp(last_day) - offset).date())


button_columns = st.sidebar.columns(2)
for number, (label, offset) in enumerate(RANGES.items()):
    selected = tuple(st.session_state["date_range"]) == (range_start(offset), last_day)
    button_columns[number % 2].button(label, key="range_" + label, on_click=set_range,
                                      args=(offset, first_day, last_day),
                                      type="primary" if selected else "secondary")

date_range = st.sidebar.date_input("Date range", min_value=first_day, max_value=last_day,
                                   key="date_range")
if len(date_range) != 2:
    st.info("Pick a start date and an end date.")
    st.stop()

view = data.loc[str(date_range[0]):str(date_range[1])]
if len(view) < 5:
    st.warning("Please select at least 5 days of data.")
    st.stop()

window = st.sidebar.slider("Rolling correlation window (days)", 30, 120, 60)

st.sidebar.header("Data file")
if st.sidebar.button("Reload from CSV"):
    get_data.clear()
    st.rerun()

# ---------------- header ----------------
st.title("Gold (XAUUSD) vs AUDUSD, USDJPY and DXY")

# one row: the live price first, then one card per series
columns = st.columns([1.25, 1, 1, 1, 1])
with columns[0]:
    with st.container(key="live_card"):
        show_live_gold(data["XAUUSD"].iloc[-1], data.index[-1].date())

for column, name in zip(columns[1:], analysis.SERIES):
    latest = view[name].iloc[-1]
    previous = view[name].iloc[-2]
    change = (latest / previous - 1) * 100
    column.metric(name, f"{latest:,.{DECIMALS[name]}f}", f"{change:+.2f}%")

st.caption(f"Prices as of {view.index[-1].date()} close. Changes are against the previous close.")

# ---------------- tabs ----------------
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["Overview", "Periods", "Correlation", "Rolling & lag", "Data quality"])

with tab1:
    st.write("**Question:** which series gained the most in the selected range?")
    rebased = analysis.rebase(view).iloc[-1].round(1)
    st.write(f"**Finding:** {rebased.idxmax()} ended highest ({rebased.max()}) and "
             f"{rebased.idxmin()} ended lowest ({rebased.min()}) if all start at 100.")
    show_figure(plots.rebased_chart(view))
    st.subheader("Summary statistics")
    st.dataframe(analysis.summary_stats(view))

with tab2:
    st.caption(f"Each period counts back from the latest date, ({view.index[-1].date()}). "
               f"Whole history is from {view.index[0].date()} to {view.index[-1].date()}.")
    periods = analysis.period_table(view)
    order = list(analysis.PERIODS)

    st.subheader("Change over each period (%)")
    show_figure(plots.period_change_chart(periods))

    st.subheader("Annualised volatility (%)")
    vol_table = periods.pivot(index="period", columns="series", values="volatility_ann_pct")
    st.dataframe(vol_table.loc[order].round(2))

    st.subheader("Gold's correlation with the others")
    st.dataframe(analysis.gold_correlation_table(view).round(3), hide_index=True)

    st.subheader("Full detail")
    st.dataframe(periods.round(4), hide_index=True)

with tab3:
    st.write("**Question:** do the series move together from day to day?")
    use = st.radio("Correlate on", ["returns", "levels"], horizontal=True)
    corr = analysis.correlation_matrix(view, use)
    left, middle, right = st.columns([1, 2, 1])
    with middle:
        show_figure(plots.correlation_heatmap(corr))
    st.caption("Price levels trend over time, so their correlation can look high by accident. "
               "Daily returns are the correct choice.")

with tab4:
    other = st.selectbox("Compare gold with", analysis.OTHERS, index=2)
    st.write(f"**Question:** is the link between gold and {other} stable over time?")
    if window >= len(view):
        st.info("The selected date range is shorter than the rolling window.")
    else:
        rolling = analysis.rolling_correlation(view, other, window)
        swing = rolling.max() - rolling.min()
        st.write(f"**Finding:** the {window}-day correlation goes from {rolling.min():.2f} "
                 f"to {rolling.max():.2f} (a swing of {swing:.2f}).")
        show_figure(plots.rolling_chart(rolling, other, window))

    st.subheader("Lagged correlation (lag k = other series leads gold by k days)")
    lags = analysis.lag_correlation(view, other)
    show_figure(plots.lag_chart(lags))

with tab5:
    st.subheader("Days dropped (a series had no price)")
    st.write(f"Days dropped because at least one series had no price: {len(dropped)}")
    if len(dropped) > 0:
        st.dataframe(dropped, hide_index=True)

    st.subheader("Missing values per column")
    st.dataframe(view.isna().sum().rename("missing"))
    st.write(f"Rows in the selected range: {len(view)}")

    st.subheader("Last ETL run")
    if last_run is not None:
        st.write(f"Rows downloaded: {last_run['rows_downloaded']} | "
                 f"rows rejected by Pydantic validation: {last_run['rows_rejected']} | "
                 f"rows before cleaning: {last_run['rows_before_cleaning']} | "
                 f"after cleaning: {last_run['rows_after_cleaning']}")
    if config.REJECTED_CSV.exists():
        rejected = pd.read_csv(config.REJECTED_CSV)
        if len(rejected) > 0:
            st.dataframe(rejected, hide_index=True)
