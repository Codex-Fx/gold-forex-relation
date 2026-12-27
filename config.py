# Settings. The API keys are read from the .env file with pydantic-settings (never written in the code).
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", extra="ignore")

    massive_api_key: str          # required: if it is missing, pydantic stops the program with a clear error
    gold_api_key: str = ""        # only used for the live gold price tile


BASE_URL = "https://api.massive.com"

# Symbols we download. The last six are the pairs that DXY is built from
# (USDJPY is used twice: as its own series and inside DXY).
SYMBOLS = ["XAUUSD", "AUDUSD", "USDJPY", "EURUSD", "GBPUSD", "USDCAD", "USDSEK", "USDCHF"]

START_DATE = "2024-11-10"   # first day to download (about 2 years of history)
PAUSE_SECONDS = 13          # wait between API calls (free plans have a per-minute limit)
OVERLAP_DAYS = 3            # re-download the last 3 days each time, in case a bar was corrected

# Massive daily bars include a short Sunday bar. True = drop Saturday/Sunday bars.
DROP_WEEKENDS = True
BARS_PER_YEAR = 252 if DROP_WEEKENDS else 313   # turns daily volatility into yearly volatility

# Files (the CSV files are our database)
DATA_DIR = BASE_DIR / "data"
PRICES_CSV = DATA_DIR / "prices.csv"
REJECTED_CSV = DATA_DIR / "rejected.csv"
LAST_RUN_CSV = DATA_DIR / "last_run.csv"
PRICE_COLUMNS = ["symbol", "date", "open", "high", "low", "close"]
