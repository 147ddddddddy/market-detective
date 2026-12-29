"""Tiny, hand-checkable cases. No market data or network required."""
import random
import unittest

import pandas as pd

from backtest import (
    backtest, backtest_overnight, buy_and_hold, evaluate_strategy,
    mean_reversion_signal, momentum_signal, random_signal,
)
from run import prepare
from simulation import after_n_down, select_top_markets


class BacktestTests(unittest.TestCase):
    def test_streak_uses_only_previous_closes(self):
        closes = pd.Series([100, 99, 98, 97, 96, 98, 99])
        returns = closes.pct_change(fill_method=None)
        signal = mean_reversion_signal(returns)
        self.assertEqual(signal.tolist(), [False] * 4 + [True, True, False])
        self.assertEqual(returns[signal].tolist(), after_n_down(returns.dropna().tolist(), 3))

    def test_moving_average_waits_for_next_open(self):
        signal = momentum_signal(pd.Series([1, 2, 3, 1, 2]), window=3)
        self.assertEqual(signal.tolist(), [False, False, False, True, False])

    def test_intraday_cost_only_on_trading_days(self):
        o = pd.Series([100, 100, 100, 100])
        c = pd.Series([200, 110, 80, 50])
        s = pd.Series([False, True, True, False])
        curve = backtest(s, o, c, 10000, cost=.01)
        expected = [10000, 11000 * .99**2, 8800 * .99**4, 8800 * .99**4]
        for actual, target in zip(curve, expected):
            self.assertAlmostEqual(actual, target)

    def test_friday_sale_includes_gap_but_no_friday_intraday_return(self):
        o = pd.Series([90, 100, 105, 125, 120])
        c = pd.Series([95, 110, 121, 130, 115])
        s = pd.Series([False, True, True, True, False])
        curve = backtest_overnight(s, o, c, 10000, cost=.01)
        gross = [10000, 11000, 12100, 13000, 12000]
        for actual, balance, sides in zip(curve, gross, [0, 1, 1, 1, 2]):
            self.assertAlmostEqual(actual, balance * .99**sides)

    def test_warmup_informs_decision_without_inheriting_a_position(self):
        dates = pd.bdate_range(end="2015-12-31", periods=50).append(pd.DatetimeIndex(["2016-01-04"]))
        data = pd.DataFrame({"Open": [100] * 50 + [200], "Close": list(range(51, 101)) + [220]}, index=dates)
        o, c, daily, _, ma = prepare(data, "2016")
        self.assertEqual(ma.tolist(), [True])
        self.assertAlmostEqual(daily.iloc[0], 1.2)
        self.assertAlmostEqual(backtest_overnight(ma, o, c, 10000).iloc[0], 11000)

    def test_drawdown_includes_initial_cash(self):
        curve = buy_and_hold(pd.Series([100, 80, 120]), 10000, .01)
        balance, total, cagr, dd = evaluate_strategy(curve, 10000, 1)
        self.assertAlmostEqual(balance, 11880)
        self.assertAlmostEqual(dd, -.208)
        self.assertAlmostEqual(total, cagr)

    def test_random_dates_are_reproducible_and_distinct(self):
        prices = pd.Series(range(50))
        a = random_signal(prices, 10, random.Random(42))
        self.assertTrue(a.equals(random_signal(prices, 10, random.Random(42))))
        self.assertEqual(a.sum(), 10)

    def test_selection_skips_empty_samples(self):
        self.assertEqual(select_top_markets([.51, None, .55, .52], 2), [2, 3])


if __name__ == "__main__":
    unittest.main()
