import itertools

import numpy as np
import pytest

from src.information import information_from_probabilities
from src.moments import asymptotic_mean, exact_first_moment


def test_first_moment_of_two_observations_per_prefix():
    # pi_hat is 0, 1/2 or 1 with probabilities 1/4, 1/2, 1/4, so E[I] = 1/2.
    assert exact_first_moment(np.array([0.5, 0.5]), np.array([2, 2])) == pytest.approx(0.5)


def test_first_moment_matches_enumeration_of_all_outcomes():
    n_i = np.array([3, 4])
    p = n_i / n_i.sum()
    total = 0.0
    for outcome in itertools.product((0, 1), repeat=int(n_i.sum())):
        counts = np.array([sum(outcome[:3]), sum(outcome[3:])])
        total += information_from_probabilities(p, counts / n_i)
    assert exact_first_moment(p, n_i) == pytest.approx(total / 2 ** n_i.sum())


@pytest.mark.parametrize("L", [1, 2, 3])
def test_bias_is_positive_decreasing_and_tends_to_the_gamma_mean(L):
    sizes = [2**L * k for k in (10, 100, 1000)]
    means = [exact_first_moment(np.full(2**L, 2**-L), np.full(2**L, n // 2**L)) for n in sizes]
    assert means[0] > means[1] > means[2] > 0
    assert means[2] / asymptotic_mean(L, sizes[2]) == pytest.approx(1.0, abs=0.01)


def test_large_counts_do_not_overflow():
    assert np.isfinite(exact_first_moment(np.array([1.0]), np.array([100_000])))


def test_inconsistent_arguments_raise():
    with pytest.raises(ValueError):
        exact_first_moment(np.array([0.5, 0.4]), np.array([2, 2]))
    with pytest.raises(ValueError):
        exact_first_moment(np.array([0.5, 0.5]), np.array([2, 0]))
