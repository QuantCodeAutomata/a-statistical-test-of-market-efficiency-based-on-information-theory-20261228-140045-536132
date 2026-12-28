import numpy as np
import pytest

from data.generate_synthetic import bernoulli_sequences
from src.information import market_information
from src.market_test import (critical_information, exact_ks_distance, first_valid_size, ks_critical_value,
                             ks_test, null_distribution, p_value, rejection_rate)


def test_p_value_for_one_return_prefix_is_exponential():
    assert p_value(0.03, 1, 100) == pytest.approx(2.0 ** (-100 * 0.03))
    assert p_value(0.0, 1, 100) == 1.0


def test_critical_information_is_the_inverse_of_the_p_value():
    for alpha in (0.05, 0.01, 0.001):
        assert critical_information(alpha, 1, 200) == pytest.approx(-np.log2(alpha) / 200)
        assert p_value(critical_information(alpha, 2, 500), 2, 500) == pytest.approx(alpha)
    assert critical_information(0.001, 1, 100) > critical_information(0.05, 1, 100)


def test_null_law_mean_grows_with_prefix_length():
    assert null_distribution(3, 100).mean() == pytest.approx(4 / (100 * np.log(2)))


def test_rejection_rate_counts_values_above_the_threshold():
    level = critical_information(0.05, 1, 100)
    assert rejection_rate(np.array([0.0, level * 1.01, level * 0.99, 1.0]), 1, 100, 0.05) == 0.5


def test_ks_test_accepts_the_null_law_and_rejects_a_shifted_one():
    sample = null_distribution(1, 100).rvs(1000, random_state=np.random.default_rng(3))
    assert ks_test(sample, 1, 100)[1] > 0.05
    assert ks_test(2 * sample, 1, 100)[1] < 0.001
    assert ks_critical_value(0.05, 1000) == pytest.approx(1.358 / np.sqrt(1000), rel=0.01)


def test_first_valid_size_requires_staying_below():
    n = (10, 20, 40, 80)
    assert first_valid_size(n, np.array([0.1, 0.03, 0.05, 0.02]), 0.04) == 80
    assert first_valid_size(n, np.full(4, 0.01), 0.04) == 10
    assert first_valid_size(n, np.full(4, 0.1), 0.04) is None


@pytest.mark.parametrize("call", [
    lambda: critical_information(1.0, 1, 100), lambda: null_distribution(0, 100),
    lambda: rejection_rate(np.array([]), 1, 100, 0.05)])
def test_bad_arguments_raise(call):
    with pytest.raises(ValueError):
        call()


def test_exact_distance_with_one_pair_comes_from_the_single_atom():
    # Two returns give one prefix-suffix pair, so I_hat = 1 with certainty.
    assert exact_ks_distance(1, 2) == pytest.approx(null_distribution(1, 2).cdf(1.0))


def test_simulated_distance_converges_to_the_exact_one():
    x = bernoulli_sequences(200_000, 10, np.random.default_rng(1))
    assert ks_test(market_information(x, 1), 1, 10)[0] == pytest.approx(exact_ks_distance(1, 10), abs=0.01)


def test_exact_distance_shrinks_with_n():
    assert exact_ks_distance(1, 16) < exact_ks_distance(1, 10) < exact_ks_distance(1, 6)


def test_exact_distance_rejects_unfeasible_sizes():
    with pytest.raises(ValueError):
        exact_ks_distance(1, 40)
