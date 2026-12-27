# Shows Pydantic rejecting bad bars. The program does not crash.  Run: python demo_rejected.py
import etl

day = 1767225600000   # 2026-01-01 in milliseconds
one_day = 86400000
bars = [
    {"t": day, "o": 4000, "h": 4050, "l": 3990, "c": 4020},                  # good
    {"t": day + one_day, "o": 4000, "h": 4050, "l": 3990, "c": -5},          # negative close
    {"t": day + 2 * one_day, "o": 4000, "h": 3900, "l": 3990, "c": 4000},    # high below low
    {"t": day + 3 * one_day, "o": 4000, "h": 4050, "l": 3990},               # close missing
]
good, rejected = etl.validate("XAUUSD", bars)
print("Good rows:", len(good))
for row in good:
    print("  ", row)
print("\nRejected rows:", len(rejected))
for row in rejected:
    print(f"   {row['date']}  field = {row['field']}   reason = {row['reason']}")
print("\nThe pipeline did not crash. The bad bars are counted and saved in data/rejected.csv.")
