# ETL = Extract (Massive API) -> Transform (pandas) -> Validate (Pydantic) -> Load (CSV)
# Run it with:  python etl.py
import datetime as dt
import sys
import time

import pandas as pd
import requests
from pydantic import BaseModel, Field, ValidationError, model_validator

import config


# ---------- Validate: every bar must look like this, or it is rejected ----------
class Bar(BaseModel):
    symbol: str = Field(min_length=6, max_length=6)
    date: dt.date
    open: float = Field(gt=0)
    high: float = Field(gt=0)
    low: float = Field(gt=0)
    close: float = Field(gt=0)

    @model_validator(mode="after")
    def high_must_not_be_below_low(self):
        if self.high < self.low:
            raise ValueError("high is below low")
        return self


# ---------- Extract ----------
def extract(symbol, start, end, api_key):
    """Ask Massive for the daily bars of one symbol. Returns a list of dicts.
    429 (too many requests) -> wait 60 s and try again. 5xx (server error) -> wait 10 s and try again."""
    url = f"{config.BASE_URL}/v2/aggs/ticker/C:{symbol}/range/1/day/{start}/{end}"
    params = {"adjusted": "true", "sort": "asc", "limit": 50000}
    headers = {"Authorization": f"Bearer {api_key}"}

    for attempt in range(1, 4):                      # up to 3 tries
        try:
            response = requests.get(url, params=params, headers=headers, timeout=30)
        except requests.RequestException as error:
            print(f"  {symbol}: network problem ({error}), try {attempt}/3")
            time.sleep(10)
            continue
        if response.status_code == 429:
            print(f"  {symbol}: 429 too many requests, waiting 60 s, try {attempt}/3")
            time.sleep(60)
        elif response.status_code >= 500:
            print(f"  {symbol}: server error {response.status_code}, waiting 10 s, try {attempt}/3")
            time.sleep(10)
        else:
            response.raise_for_status()              # 401/403/404 -> error, no point to retry
            return response.json().get("results", [])   # no bars -> empty list
    raise RuntimeError(f"{symbol}: API did not answer after 3 tries")


def to_date(milliseconds):
    """'t' in a Massive bar is the start of the day in milliseconds (UTC)."""
    return dt.datetime.fromtimestamp(milliseconds / 1000, tz=dt.timezone.utc).date()


# ---------- Validate ----------
def validate(symbol, raw_bars):
    """Check every bar with Pydantic. Returns (good_rows, rejected_rows). Never crashes on a bad bar."""
    good_rows = []
    rejected_rows = []
    for bar in raw_bars:
        day = None
        try:
            day = to_date(bar["t"])
            row = Bar(symbol=symbol, date=day, open=bar.get("o"), high=bar.get("h"),
                      low=bar.get("l"), close=bar.get("c"))
            good_rows.append(row.model_dump(mode="json"))     # date becomes 'YYYY-MM-DD' text
        except ValidationError as error:
            first = error.errors()[0]
            field = first["loc"][0] if first["loc"] else "row"
            rejected_rows.append({"symbol": symbol, "date": day, "field": field, "reason": first["msg"]})
        except (KeyError, TypeError) as error:
            rejected_rows.append({"symbol": symbol, "date": day, "field": "t", "reason": "bad bar: " + str(error)})
    return good_rows, rejected_rows


# ---------- Transform ----------
def clean(df):
    """Clean the table with pandas. Returns (clean_table, list of steps we did)."""
    steps = []
    before = len(df)

    df["date"] = pd.to_datetime(df["date"])
    for column in ["open", "high", "low", "close"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")
    steps.append("converted date and price columns to the right types")

    n = len(df)
    df = df.dropna(subset=config.PRICE_COLUMNS)
    steps.append(f"removed {n - len(df)} rows with missing values")

    if config.DROP_WEEKENDS:
        n = len(df)
        df = df[df["date"].dt.day_of_week < 5]       # 5 = Saturday, 6 = Sunday
        steps.append(f"removed {n - len(df)} weekend rows")

    n = len(df)
    df = df.drop_duplicates(subset=["symbol", "date"], keep="last")   # keep="last" = the newest download wins
    steps.append(f"removed {n - len(df)} duplicate rows")

    df = df.sort_values(["symbol", "date"]).reset_index(drop=True)
    steps.append(f"rows before cleaning: {before}, after cleaning: {len(df)}")
    return df, steps


# ---------- Load ----------
def read_old_prices():
    """The CSV from the last run (empty table if this is the first run)."""
    if config.PRICES_CSV.exists():
        return pd.read_csv(config.PRICES_CSV, parse_dates=["date"])
    return pd.DataFrame(columns=config.PRICE_COLUMNS)


def find_start_date(symbol, old):
    """First run: download from START_DATE. Later runs: only the newest days."""
    mine = old[old["symbol"] == symbol]
    if mine.empty:
        return config.START_DATE
    last_day = mine["date"].max().date()
    return (last_day - dt.timedelta(days=config.OVERLAP_DAYS)).isoformat()   # download a few old days again to catch updates.


def load(df, rejected_rows):
    config.DATA_DIR.mkdir(exist_ok=True)
    df.to_csv(config.PRICES_CSV, index=False, date_format="%Y-%m-%d")   # index=False: do not write the 0,1,2.. row numbers
    rejected = pd.DataFrame(rejected_rows, columns=["symbol", "date", "field", "reason"])
    rejected.to_csv(config.REJECTED_CSV, index=False)


def run_update():
    settings = config.Settings()      # reads the key from .env. Stops here if the key is missing
    today = dt.date.today().isoformat()
    old = read_old_prices()

    new_rows = []
    rejected_rows = []
    failed = []
    for symbol in config.SYMBOLS:
        start = find_start_date(symbol, old)
        try:
            raw = extract(symbol, start, today, settings.massive_api_key)
        except (requests.HTTPError, RuntimeError) as error:
            print(f"{symbol}: FAILED ({error}). Old rows are kept.")
            failed.append(symbol)
            continue                  # the other symbols still run
        rows, rejected = validate(symbol, raw)
        print(f"{symbol}: {len(rows)} rows OK, {len(rejected)} rejected (from {start})")
        new_rows += rows
        rejected_rows += rejected
        time.sleep(config.PAUSE_SECONDS)

    # old rows + new rows -> clean (duplicates removed) -> save
    combined = pd.concat([old, pd.DataFrame(new_rows, columns=config.PRICE_COLUMNS)], ignore_index=True)
    before = len(combined)
    combined, steps = clean(combined)
    print("Cleaning report:")
    for step in steps:
        print("  -", step)
    load(combined, rejected_rows)

    status = "OK" if not failed else "FAILED: " + ", ".join(failed)
    log = pd.DataFrame([{
        "ran_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"),
        "status": status,
        "rows_downloaded": len(new_rows),
        "rows_rejected": len(rejected_rows),
        "rows_before_cleaning": before,
        "rows_after_cleaning": len(combined),
    }])
    log.to_csv(config.LAST_RUN_CSV, index=False)
    print(f"Saved {len(combined)} rows to prices.csv, {len(rejected_rows)} rejected rows to rejected.csv.")
    print(status)
    return {"status": status, "rows": len(combined), "rejected": len(rejected_rows)}


if __name__ == "__main__":
    result = run_update()
    if result["status"] != "OK":
        sys.exit(1)       # GitHub Actions shows a red cross
