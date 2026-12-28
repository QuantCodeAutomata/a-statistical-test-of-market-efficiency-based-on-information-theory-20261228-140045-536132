import json

import numpy as np
import pandas as pd
import pytest

from data.data_loader import DataError, load_close, validate_closes
from data.generate_synthetic import bernoulli_sequences, conditional_suffix_counts, markov_sequences


def bars(dates: list[str], closes: list[float]) -> pd.DataFrame:
    return pd.DataFrame({"date": pd.to_datetime(dates), "close": closes})


def test_valid_bars_become_a_sorted_close_series():
    closes = validate_closes(bars(["2021-01-05", "2021-01-04"], [2.0, 1.0]), "A", "2021-01-01", "2021-12-31")
    assert closes.tolist() == [1.0, 2.0]


@pytest.mark.parametrize("frame", [
    bars([], []),
    bars(["2021-01-04", "2021-01-04"], [1.0, 2.0]),
    bars(["2020-12-31"], [1.0]),
    bars(["2021-01-04"], [0.0]),
    bars(["2021-01-04"], [np.nan]),
])
def test_invalid_bars_raise(frame):
    with pytest.raises(DataError):
        validate_closes(frame, "A", "2021-01-01", "2021-12-31")


def test_cached_download_is_reused(tmp_path):
    stem = "yahoo_idx-X_2021-01-01_2021-01-31"
    bars(["2021-01-04", "2021-01-05"], [1.0, 2.0]).to_csv(tmp_path / f"{stem}.csv", index=False)
    (tmp_path / f"{stem}.json").write_text(json.dumps({"source": "Yahoo Finance", "data_source": "yahoo"}))
    closes, meta = load_close("^X", "yahoo", "2021-01-01", "2021-01-31", cache_dir=tmp_path)
    assert closes.tolist() == [1.0, 2.0]
    assert meta["bars"] == 2 and meta["last_date"] == "2021-01-05"


def test_unknown_source_raises(tmp_path):
    with pytest.raises(ValueError):
        load_close("A", "elsewhere", "2021-01-01", "2021-01-31", cache_dir=tmp_path)


def test_efficient_market_series_are_fair():
    x = bernoulli_sequences(200, 500, np.random.default_rng(0))
    assert x.shape == (200, 500) and set(np.unique(x)) == {0, 1}
    assert x.mean() == pytest.approx(0.5, abs=0.01)


@pytest.mark.parametrize("pi", [0.2, 0.5, 0.9])
def test_markov_chain_keeps_its_state_with_probability_pi(pi):
    x = markov_sequences(200, 500, pi, np.random.default_rng(0))
    assert np.mean(x[:, 1:] == x[:, :-1]) == pytest.approx(pi, abs=0.01)


def test_markov_probability_outside_unit_interval_raises():
    with pytest.raises(ValueError):
        markov_sequences(2, 10, 1.5, np.random.default_rng(0))


def test_conditional_counts_stay_within_prefix_counts():
    n_i = np.array([3, 40])
    counts = conditional_suffix_counts(n_i, 1000, np.random.default_rng(0))
    assert counts.shape == (1000, 2) and np.all((counts >= 0) & (counts <= n_i))
