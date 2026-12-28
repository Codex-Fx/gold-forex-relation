# Gold vs AUDUSD, USDJPY and DXY

Project 1 (ETL + EDA) for Programming for AI.
I download daily prices from Massive.com, clean them with pandas, check them with Pydantic, save them in CSV files, and show the analysis in a Streamlit dashboard.

---

## 👨‍💻 Made by PySquad.

- Mian Abdullah Tariq
- Zeeshan Mursleen
- Muhammad Dayan

*BS Artificial Intelligence — Group Project 1*


- App: https://gold-forex-relation.streamlit.app/?embed=true
- Repo: https://github.com/Codex-Fx/gold-forex-relation

## Steps of the pipeline

1. **Extract** (`etl.py`): requests to the Massive API, key read from `.env` with pydantic-settings. If the API says 429 or 5xx, the code waits and tries again.
2. **Transform** (`etl.py`): pandas fixes types, drops missing values, drops duplicates and weekend bars. The row count before and after is printed.
3. **Validate** (`etl.py`): every bar goes through a Pydantic `Bar` model. A bad bar is saved in `data/rejected.csv`, the program does not crash.
4. **Load** (`etl.py`): `data/prices.csv` is written with `index=False`. On the next run the old file is read, only the new days are downloaded, and duplicates are dropped, so no rows are repeated.
5. **EDA** (`eda.py`, `analysis.py`, `plots.py`): 4 questions, each with numbers, a plot and a finding.

## Files

| File | What it does |
|---|---|
| `config.py` | settings, symbols, paths |
| `etl.py` | extract, transform, validate, load |
| `analysis.py` | calculations (returns, correlation, volatility) on the CSV |
| `plots.py` | matplotlib charts |
| `eda.py` | EDA script, saves pictures in `plots/` |
| `app.py` | Streamlit dashboard |
| `demo_rejected.py` | shows Pydantic rejecting bad records |
| `data/` | `prices.csv`, `rejected.csv`, `last_run.csv` |

## How to run

```
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Make a file called `.env` (copy `.env.example`) and put my keys in it :

```
MASSIVE_API_KEY=... from massive.com
GOLD_API_KEY=...    from goldapi.dev
```

Then:

```
python etl.py
python eda.py
python demo_rejected.py
python -m streamlit run app.py
```

The first `python etl.py` takes about 2 minutes because of the pause between API calls. Next runs are faster.

## Postman

```
GET https://api.massive.com/v2/aggs/ticker/C:XAUUSD/range/1/day/2024-11-10/2026-12-19?adjusted=true&sort=asc&limit=50000
Header: Authorization: Bearer <my key>
```

## Daily update

A GitHub Action (`.github/workflows/update_data.yml`) runs `etl.py` every day and commits the new CSV files. The key is saved in GitHub Secrets, not in the code.
