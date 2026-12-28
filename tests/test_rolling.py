import numpy as np
import pandas as pd
import pytest

from src.information import market_information
from src.rolling import daily_closes_at, rolling_information
from src.symbolic import binary_series


def random_closes(size: int) -> pd.Series:
    walk = np.random.default_rng(5).normal(size=size).cumsum() + 100
    return pd.Series(walk, index=pd.date_range("2021-01-01", periods=size))


def test_each_date_uses_the_last_window_of_returns():
    closes = random_closes(40)
    result = rolling_information(closes, 20, 1)
    assert len(result) == 20 and result.index[0] == closes.index[20]
    expected = market_information(binary_series(closes.to_numpy()[19:40]), 1)
    assert result.iloc[-1] == pytest.approx(expected)


def test_future_prices_do_not_change_past_values():
    closes = random_closes(60)
    changed = closes.copy()
    changed.iloc[45:] = changed.iloc[45:][::-1].to_numpy() + 7
    pd.testing.assert_series_equal(
        rolling_information(closes, 20, 1).loc[:closes.index[44]],
        rolling_information(changed, 20, 1).loc[:closes.index[44]])


def test_window_needs_enough_closes_in_order():
    with pytest.raises(ValueError):
        rolling_information(random_closes(20), 20, 1)
    with pytest.raises(ValueError):
        rolling_information(random_closes(30)[::-1], 20, 1)


def test_daily_close_is_the_bar_ending_at_the_cutoff():
    hourly = pd.Series(np.arange(48.0) + 1, index=pd.date_range("2021-03-01", periods=48, freq="h"))
    assert daily_closes_at(hourly, 24).tolist() == [24.0, 48.0]
    assert daily_closes_at(hourly, 1).tolist() == [1.0, 25.0]
    with pytest.raises(ValueError):
        daily_closes_at(hourly, 0)
