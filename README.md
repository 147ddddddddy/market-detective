# Market Detective

**Does SPY rebound after three down days, and can an investor capture that rebound at the next open?**

In the 2016–2025 holdout, SPY closed higher on **59.31%** of days following three declines, compared with **55.49%** of all days. The trading rule earned **2.13% annualized** after costs. Buy and hold earned **14.87%** with a deeper drawdown.

![Annualized returns and maximum drawdowns for the four portfolios](recorded/holdout.png)

## What the signal measures

| Period | Daily returns | Signals | Up overall | Up after three declines | Mean return overall | Mean after three declines |
|---|---:|---:|---:|---:|---:|---:|
| 2000–2015 development | 4,024 | 351 | 53.90% | 60.40% | 0.0239% | 0.2601% |
| 2016–2025 holdout | 2,514 | 204 | 55.49% | 59.31% | 0.0611% | 0.2819% |

These returns run from the previous close to today's close. A trader entering at the open misses the overnight move. For example, if SPY closes at 100, opens at 102 and closes at 101, the table counts an up day. The trade loses 0.98% before costs.

The reversal rule also traded on only 204 of 2,514 holdout days (8.11%). Its smaller drawdown came with much less time in the market.

## How the portfolios were built

Each account starts with USD 10,000. The comparison uses a cost of 2 basis points (0.02%) per buy or sale. Signals use information available before the open.

| Strategy | Execution | Holdout balance | Maximum drawdown |
|---|---|---:|---:|
| Buy and hold | Buy at the first close and hold | $40,017.29 | −33.72% |
| Mean reversion | After three consecutive down days, buy at the open and sell at the close | $12,342.09 | −14.30% |
| MA50 trend | At the open, hold SPY if yesterday's close exceeded its 50-day average, otherwise hold cash | $21,220.29 | −17.90% |
| Random | Trade 204 distinct dates intraday, sampled with seed 42 | $9,343.13 | −12.61% |

Overlapping streaks count. MA50 earns the overnight return on the previous position and pays costs only when switching. The holdout uses 2015 for signal history and starts in cash. Open positions are valued at the final close with no forced sale. Cash earns zero. The model assumes fractional shares, fills at adjusted daily prices and no additional slippage or taxes.

## Two checks on the original hypothesis

**Selection bias.** In 1,000 synthetic markets with independent, equally likely up and down days, the ten highest historical conditional up rates averaged 55.46%. In a fresh 5,000-day simulation for each market, the same ten averaged 50.05%.

**Random trading dates.** On SPY in 2000–2015, 23 of 1,000 random schedules finished above the reversal rule's $14,524.67 before costs. Each schedule sampled 351 dates without replacement. The trade count was matched after observing the period. This comparison ignores clustering and the exploration of multiple streak lengths. It does not establish a persistent edge. The holdout table shows only one random draw.

![Cost sensitivity of mean reversion and MA50 on the development period](recorded/costs.png)

In the development period, mean reversion incurred 702 one-way charges versus 291 for MA50. Applying the same proportional fee to each side puts their estimated crossover near 2.35 basis points.

## Run locally

From the project folder in Windows PowerShell with Python 3.11 installed, run

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe simulation.py
.\.venv\Scripts\python.exe run.py
```

`run.py` requests adjusted daily SPY prices from Yahoo Finance through yfinance. To use a local export, run `.\.venv\Scripts\python.exe run.py --csv data/spy.csv` with ascending `Date,Open,Close` columns covering 2000–2025. Use ISO dates and the same adjustment basis for both prices.

Fresh tables, equity curves and the random-date histogram go to `outputs/`. The [recorded summaries](recorded/) preserve the original run. Vendor revisions and rounding can change results. Raw quotes are excluded. Run `python figures.py` in the project environment to redraw the two README figures offline from the recorded tables.
