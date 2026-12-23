"""Run from the project folder: python python/analysis.py"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

raw = pd.read_csv("data/monthly_data.csv")
raw["Commodities"] = raw["Commodities"].str.replace("DaI", "Dal").str.replace("lodised", "Iodised")
df = raw.melt(id_vars="Commodities", var_name="month", value_name="price").rename(columns={"Commodities": "commodity"})
df["month"] = pd.to_datetime(df["month"], format="%b-%y")
df = df.sort_values(["commodity", "month"]).reset_index(drop=True)
# Data fix: Gram Dal Jul-2019 is 6614 (previous month 66.16), read as a missing decimal point
bad = (df.commodity == "Gram Dal") & (df.month == "2019-07-01") & (df.price > 1000)
df.loc[bad, "price"] = df.loc[bad, "price"] / 100
print("Rows corrected:", bad.sum())
assert not df.duplicated(["commodity", "month"]).any() and (df.price > 0).all()

g = df.groupby("commodity").price
df["mom_pct"] = g.pct_change() * 100
df["yoy_pct"] = g.pct_change(12) * 100
df["avg_12m"] = g.transform(lambda s: s.shift(1).rolling(12).mean())  # previous 12 months only
df["alert"] = (df.price > 1.15 * df.avg_12m).astype(int)  # 15% threshold is our assumption

# One-month-ahead backtest on the last 24 months; each forecast uses past data only
wide = df.pivot(index="month", columns="commodity", values="price")
ratio = wide / wide.shift(1)
rows = []
for i in range(len(wide) - 24, len(wide)):
    month = wide.index[i]
    season = ratio.iloc[:i][ratio.index[:i].month == month.month].median()
    preds = {"Last month": wide.iloc[i-1], "3-month average": wide.iloc[i-3:i].mean(),
             "Seasonal": wide.iloc[i-1] * season}
    for model, p in preds.items():
        ape = (p - wide.iloc[i]).abs() / wide.iloc[i] * 100
        rows += [(model, c, v) for c, v in ape.items()]
scores = (pd.DataFrame(rows, columns=["model", "commodity", "mape"])
          .groupby(["commodity", "model"], as_index=False).mape.mean())
focus = ["Onion", "Potato", "Gram Dal", "Tur/Arhar Dal", "Urad Dal", "Moong Dal", "Masoor Dal"]
print(scores[scores.commodity.isin(focus)].pivot(index="commodity", columns="model", values="mape").round(2))
print("Average MAPE on focus items:\n", scores[scores.commodity.isin(focus)].groupby("model").mape.mean())
print("Volatility (std of monthly % change):\n", df.groupby("commodity").mom_pct.std().sort_values(ascending=False).head(5))
print("Alert months:\n", df[df.commodity.isin(focus)].groupby("commodity").alert.sum())

sns.set_theme(style="whitegrid")
def save(name):
    plt.tight_layout(); plt.savefig(f"outputs/charts/{name}.png", dpi=150); plt.close()
for name, items in {"vegetables": ["Onion", "Potato", "Tomato"], "pulses": focus[2:]}.items():
    plt.figure(figsize=(11, 4.5))
    sns.lineplot(data=df[df.commodity.isin(items)], x="month", y="price", hue="commodity")
    plt.ylabel("Rs per kg"); plt.title(f"Monthly retail prices: {name}"); save(name)
heat = df[df.commodity.isin(["Onion", "Potato", "Tomato"])].copy()
heat["m"] = heat.month.dt.month
plt.figure(figsize=(11, 3))
sns.heatmap(heat.pivot_table(index="commodity", columns="m", values="mom_pct"), annot=True, fmt=".1f", cmap="RdYlGn_r", center=0)
plt.title("Average % change by calendar month"); save("seasonality")

df.to_csv("outputs/prices_clean.csv", index=False, date_format="%Y-%m-%d")
scores.to_csv("outputs/model_scores.csv", index=False)
