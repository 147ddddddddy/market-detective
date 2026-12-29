"""Run the SPY experiments. Original results stay in recorded/."""
import argparse
import random
from pathlib import Path

import pandas as pd

import figures
from backtest import (
    backtest, backtest_overnight, buy_and_hold, evaluate_strategy,
    mean_reversion_signal, momentum_signal, monte_carlo_backtest, random_signal,
)

CAPITAL = 10_000
COST = 0.0002
SEED = 42
OUT = Path(__file__).resolve().parent / "outputs"


def load_prices(csv=None):
    if csv:
        data = pd.read_csv(csv)
        # Preserve the local trading date when a timestamp includes a UTC offset.
        data.index = pd.to_datetime(data.pop("Date").astype(str).str[:10], format="%Y-%m-%d")
    else:
        import yfinance as yf
        data = yf.Ticker("SPY").history(start="2000-01-01", end="2026-01-01",
                                        auto_adjust=True)
        if not data.empty:
            data.index = data.index.tz_localize(None)
    if data.empty:
        raise ValueError("No data. Try an adjusted daily CSV with --csv.")
    if data.index.hasnans or data.index.has_duplicates or not data.index.is_monotonic_increasing:
        raise ValueError("Expected unique, ascending trading dates.")
    prices = data.loc["2000":"2025", ["Open", "Close"]].astype(float)
    if not ((prices > 0) & (prices < float("inf"))).all().all():
        raise ValueError("Open and Close must be positive finite prices.")
    counts = prices.groupby(prices.index.year).size().reindex(range(2000, 2026), fill_value=0)
    if not counts.between(230, 263).all():
        raise ValueError("Expected daily prices covering each year from 2000 to 2025.")
    return prices


def prepare(data, start):
    # Compute signals before cutting the warm-up year. No existing position carries in.
    daily = data["Close"].pct_change(fill_method=None)
    mr = mean_reversion_signal(daily)
    ma = momentum_signal(data["Close"], 50)
    return (data["Open"].loc[start:], data["Close"].loc[start:],
            daily.loc[start:].dropna(), mr.loc[start:], ma.loc[start:])


def development_checks(o, c, mr, ma, out):
    rows = []
    for bp in [0, 1, 2, 5, 10]:
        m = backtest(mr, o, c, CAPITAL, bp / 10_000)
        trend = backtest_overnight(ma, o, c, CAPITAL, bp / 10_000)
        rows.append([bp, m.iloc[-1], trend.iloc[-1]])
    costs = pd.DataFrame(rows, columns=["one_way_bps", "mean_reversion_usd", "ma50_usd"])
    costs.to_csv(out / "costs.csv", index=False, float_format="%.2f")

    k = int(mr.sum())
    gross_mr = rows[0][1]
    balances = monte_carlo_backtest(o, c, CAPITAL, k, 1000, cost=0, seed=SEED)
    balances.to_csv(out / "random_balances.csv", index=False)
    summary = dict(period="2000-2015", one_way_bps=0, seed=SEED, runs=len(balances),
                   trades=k, mean_usd=balances.mean(), median_usd=balances.median(),
                   std_usd=balances.std(), min_usd=balances.min(), max_usd=balances.max(),
                   mean_reversion_usd=gross_mr, strictly_higher=int((balances > gross_mr).sum()))
    pd.DataFrame([summary]).to_csv(out / "random_summary.csv", index=False, float_format="%.2f")
    figures.histogram(balances, gross_mr, buy_and_hold(c, CAPITAL).iloc[-1], out / "random.png")


def run(data, out=OUT):
    out.mkdir(exist_ok=True, parents=True)
    stats = []
    for start, end, years in [("2000", "2015", 16), ("2016", "2025", 10)]:
        period = f"{start}-{end}"
        history = data.loc["2000" if start == "2000" else "2015":end]
        o, c, daily, mr, ma = prepare(history, start)
        sample = daily.loc[mr.reindex(daily.index)]
        stats.append(dict(period=period, days=len(daily), signals=len(sample),
                          up_pct=100 * (daily > 0).mean(), up_after_three_pct=100 * (sample > 0).mean(),
                          mean_pct=100 * daily.mean(), mean_after_three_pct=100 * sample.mean()))
        rand = random_signal(c, int(mr.sum()), random.Random(SEED))
        curves = pd.DataFrame({
            "Buy and hold": buy_and_hold(c, CAPITAL, COST),
            "Mean reversion": backtest(mr, o, c, CAPITAL, COST),
            "MA50 trend": backtest_overnight(ma, o, c, CAPITAL, COST),
            "Random": backtest(rand, o, c, CAPITAL, COST),
        })
        rows = []
        for name, curve in curves.items():
            balance, total, cagr, drawdown = evaluate_strategy(curve, CAPITAL, years)
            rows.append([name, balance, total * 100, cagr * 100, drawdown * 100])
        scores = pd.DataFrame(rows, columns=["strategy", "final_usd", "return_pct",
                                             "cagr_pct", "max_drawdown_pct"])
        print(period, "at 2 bp per side")
        print(scores.round(2).to_string(index=False))
        scores.to_csv(out / f"scores_{period}.csv", index=False, float_format="%.2f")
        curves.to_csv(out / f"curves_{period}.csv", index_label="Date")
        figures.paths_figure(curves, f"Portfolio values, {period}",
                             "Starting balance of $10,000   ·   2 bp per side   ·   Random uses one draw with seed 42",
                             out / f"curves_{period}.png")
        if start == "2000":
            development_checks(o, c, mr, ma, out)
    pd.DataFrame(stats).to_csv(out / "conditional.csv", index=False, float_format="%.4f")
    print("Saved results in", out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, help="Daily adjusted SPY prices with Date,Open,Close")
    args = parser.parse_args()
    run(load_prices(args.csv))
