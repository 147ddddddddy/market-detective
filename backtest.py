"""SPY strategy rules. Signals refer to positions held AFTER today's open."""

import random

import pandas as pd


def buy_and_hold(prices, initial_capital, cost=0):
    """Enter at the first adjusted close. The last value is marked to market."""
    return initial_capital * (1 - cost) * (prices / prices.iloc[0])


def mean_reversion_signal(returns):
    """A fourth consecutive down day can trigger another trade tomorrow."""
    return ((returns.shift(1) < 0)
            & (returns.shift(2) < 0)
            & (returns.shift(3) < 0))


def momentum_signal(prices, window=50):
    moving_average = prices.rolling(window).mean()
    signal = prices > moving_average
    return signal.shift(1, fill_value=False)


def random_signal(prices, num_trades, rng):
    signal = pd.Series(False, index=prices.index)
    selected_days = rng.sample(range(len(signal)), num_trades)
    signal.iloc[selected_days] = True
    return signal


def backtest(signal, open_prices, close, initial_capital, cost=0):
    """Each trading day starts and ends in cash. Cost is per side."""
    daily_returns = close / open_prices - 1
    strategy_returns = signal * daily_returns
    cost_factor = (1 - cost) ** (2 * signal.astype(int))
    return initial_capital * (cost_factor * (1 + strategy_returns)).cumprod()


def backtest_overnight(signal, open_prices, close, initial_capital, cost=0):
    """Carry yesterday's position through the gap. Rebalance at today's open."""
    overnight = open_prices / close.shift(1) - 1
    overnight.iloc[0] = 0.0  # The account starts in cash, even with warm-up data.
    intraday = close / open_prices - 1
    yesterday_signal = signal.shift(1, fill_value=False)
    trade = signal != yesterday_signal
    cost_factor = (1 - cost) ** trade.astype(int)
    growth = (1 + yesterday_signal * overnight) * (1 + signal * intraday)
    return initial_capital * (growth * cost_factor).cumprod()


def evaluate_strategy(portfolio, initial_capital, years):
    final_balance = portfolio.iloc[-1]
    total_return = final_balance / initial_capital - 1
    cagr = (final_balance / initial_capital) ** (1 / years) - 1
    running_max = portfolio.cummax().clip(lower=initial_capital)
    max_drawdown = (portfolio / running_max - 1).min()
    return final_balance, total_return, cagr, max_drawdown


def monte_carlo_backtest(open_prices, close, initial_capital, num_trades,
                         num_simulations=1000, cost=0, seed=42):
    """Randomize dates on the same price history. Seed only once per experiment."""
    rng = random.Random(seed)
    final_balances = []
    for _ in range(num_simulations):
        signal = random_signal(close, num_trades, rng)
        curve = backtest(signal, open_prices, close, initial_capital, cost)
        final_balances.append(curve.iloc[-1])
    return pd.Series(final_balances, name="final_usd")
