"""Properties of the empirical study on a reduced slice of real prices."""

import numpy as np
import pytest

from data.data_loader import fetch_hourly_closes
from exp.exp5 import rejection_shares
from src.market_test import rejection_rate
from src.rolling import daily_closes_at, rolling_information

pytestmark = pytest.mark.market_data

WINDOW = 50  # half the window of Section 4, for a six-month slice


def test_crypto_trades_every_day_and_exchanges_do_not(market_slice):
    assert market_slice["BTC/USD"][1]["bars"] == 181
    assert 115 <= market_slice["Perficient"][1]["bars"] <= 130
    assert 115 <= market_slice["CAC 40"][1]["bars"] <= 130


def test_rolling_information_is_causal_and_bounded(market_slice):
    for closes, _ in market_slice.values():
        full = rolling_information(closes, WINDOW, 1)
        truncated = rolling_information(closes.iloc[:-10], WINDOW, 1)
        assert len(full) == len(closes) - WINDOW
        assert ((full >= 0) & (full <= 1)).all()
        np.testing.assert_array_equal(full.iloc[:-10], truncated)


def test_stricter_levels_reject_no_more_often(market_slice):
    closes, _ = market_slice["CAC 40"]
    information = rolling_information(closes, WINDOW, 1).to_numpy()
    shares = [rejection_rate(information, 1, WINDOW, alpha) for alpha in (0.05, 0.01, 0.001)]
    assert shares[0] >= shares[1] >= shares[2]


def test_rejection_shares_report_the_first_date(market_slice):
    closes, _ = market_slice["BTC/USD"]
    shares = rejection_shares(closes, WINDOW)
    assert shares["first_estimation_date"] == "2021-02-20"
    assert 0 <= shares["rejected_pct_at_95.0"] <= 100


def test_midnight_hourly_closes_rebuild_the_daily_bars(market_slice, request):
    daily, _ = market_slice["BTC/USD"]
    cache_dir = request.config.cache.mkdir("market_slice")
    hourly = fetch_hourly_closes("X:BTCUSD", "2021-01-01", "2021-02-28", 1, cache_dir=cache_dir)
    rebuilt = daily_closes_at(hourly, 24)
    assert len(rebuilt) == 59
    np.testing.assert_allclose(rebuilt, daily.iloc[:59], rtol=1e-6)
