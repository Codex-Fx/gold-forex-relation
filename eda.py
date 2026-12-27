# EDA: 4 questions. For each one: a number, a picture and a finding.
# Run with:  python eda.py   (pictures are saved in the folder plots/)
import matplotlib
matplotlib.use("Agg")           # draw to files, no window
import pandas as pd

import analysis
import config
import plots

PLOTS = config.BASE_DIR / "plots"
PLOTS.mkdir(exist_ok=True)

prices = analysis.load_prices()

print("\nmissing values per column:")
print(prices.isna().sum())
print("\nrows per symbol:")
print(prices.groupby("symbol")["date"].count())
print("\nfirst day:", prices["date"].min().date(), "| last day:", prices["date"].max().date())

data = analysis.prepare(prices)
print("\nDays used in the analysis (all four series have a price):", len(data))

# ---- Question 1 ----
print("\n=== QUESTION 1: Which series gained the most since the start? ===")
rebased = analysis.rebase(data)                                                   # every series starts at 100, for fair comparison
end_values = rebased.iloc[-1].round(1)
print("Value at the end if every series started at 100:")
print(end_values)
print(f"Finding: {end_values.idxmax()} ended highest ({end_values.max()}) and {end_values.idxmin()} ended lowest ({end_values.min()}).")
plots.rebased_chart(data).savefig(PLOTS / "1_rebased.png")
print("(picture saved: plots/1_rebased.png)")

# ---- Question 2 ----
print("\n=== QUESTION 2: Does gold move together with the others from day to day? ===")
gold_corr = analysis.correlation_matrix(data, "returns").loc["XAUUSD", analysis.OTHERS]
print("Correlation of gold's daily returns with the others:")
print(gold_corr.round(3))
strongest = gold_corr.abs().idxmax()
print(f"Finding: the strongest link is with {strongest} ({gold_corr[strongest]:.2f}). "
      "A value near 0 means they hardly move together; near -1 means they move opposite.")
plots.correlation_heatmap(analysis.correlation_matrix(data, "returns")).savefig(PLOTS / "2_correlation.png")
plots.returns_scatter(data, strongest).savefig(PLOTS / f"2_scatter_gold_vs_{strongest}.png")
print("(picture saved: plots/2_correlation.png)")
print(f"(picture saved: plots/2_scatter_gold_vs_{strongest}.png)")

# ---- Question 3 ----
print("\n=== QUESTION 3: Which series is the most risky (volatile)? ===")
vol = (data[[n + "_ret" for n in analysis.SERIES]].std() * (config.BARS_PER_YEAR ** 0.5) * 100)
vol.index = analysis.SERIES
print("Yearly volatility (%):")
print(vol.round(2))
print(f"Finding: {vol.idxmax()} is the most volatile series ({vol.max():.1f} % a year).")
plots.returns_boxplot(data).savefig(PLOTS / "3_boxplot.png")
print("(picture saved: plots/3_boxplot.png)")

# ---- Question 4 ----
print("\n=== QUESTION 4: Does the link between gold and the dollar index stay the same over time? ===")
rolling = analysis.rolling_correlation(data, "DXY", 60)
print(f"60-day rolling correlation: lowest {rolling.min():.2f} (on {rolling.idxmin().date()}), "
      f"highest {rolling.max():.2f} (on {rolling.idxmax().date()}).")
swing = rolling.max() - rolling.min()
if swing > 0.5:                                                           # above 0.5, we say the link changes over time
    print(f"Finding: the link is not fixed. It swings by {swing:.2f} between periods.")
else:
    print(f"Finding: the link is fairly stable (it moves only {swing:.2f}).")
plots.rolling_chart(rolling, "DXY", 60).savefig(PLOTS / "4_rolling_gold_vs_DXY.png")
print("(picture saved: plots/4_rolling_gold_vs_DXY.png)")

print("\nDone. Open the folder plots/ to see the pictures.")
