import numpy as np
import pytest
from scipy.stats import entropy

from src.information import (binary_entropy, empirical_probabilities, entropies,
                             information_from_counts, market_information)
from src.symbolic import prefix_suffix_counts


def test_binary_entropy_matches_scipy_and_zero_log_zero():
    assert binary_entropy(np.array([0.0, 1.0, 0.5])).tolist() == [0.0, 0.0, 1.0]
    assert binary_entropy(0.3) == pytest.approx(entropy([0.3, 0.7], base=2))


def test_perfectly_predictable_series_carries_one_bit():
    assert market_information(np.tile([0, 1], 20), 1) == pytest.approx(1.0)
    assert market_information(np.ones(30, dtype=int), 1) == pytest.approx(1.0)


def test_information_vanishes_exactly_when_every_suffix_probability_is_half():
    assert information_from_counts(np.array([4, 6]), np.array([2, 3])) == 0.0
    assert information_from_counts(np.array([4, 6]), np.array([2, 4])) > 0.0


def test_prefix_without_observations_is_ignored():
    assert information_from_counts(np.array([0, 10]), np.array([0, 5])) == 0.0


@pytest.mark.parametrize("L", [1, 2, 3])
def test_estimator_is_the_entropy_difference_and_stays_in_unit_interval(L):
    x = np.random.default_rng(1).integers(0, 2, size=(200, 60))
    information = market_information(x, L)
    p_hat, pi_hat = empirical_probabilities(*prefix_suffix_counts(x, L))
    h_prefix, h_full, h_star = entropies(p_hat, pi_hat)
    np.testing.assert_allclose(information, h_star - h_full, atol=1e-12)
    np.testing.assert_allclose(h_star, 1.0 + h_prefix)
    assert np.all((information >= 0) & (information <= 1))


def test_information_grows_with_the_distance_from_half():
    values = [information_from_counts(np.array([10, 10]), np.array([5 + k, 5 - k])) for k in range(6)]
    assert np.all(np.diff(values) > 0)


def test_single_pair_series():
    assert market_information(np.array([0, 1]), 1) == pytest.approx(1.0)


@pytest.mark.parametrize("n_i, m_i", [([0, 0], [0, 0]), ([3, 3], [4, 0]), ([3, 3], [-1, 0])])
def test_impossible_counts_raise(n_i, m_i):
    with pytest.raises(ValueError):
        empirical_probabilities(np.array(n_i), np.array(m_i))
