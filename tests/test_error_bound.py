import numpy as np
import pytest

from src.error_bound import crossover_sample_size, error_bound, exact_remainder, lah_number, summand


def test_lah_numbers_of_order_four():
    assert [lah_number(4, k) for k in range(1, 5)] == [24, 36, 12, 1]


def test_bound_at_the_first_point_of_figure_1():
    assert error_bound(2, 200, 0.5, 1.0, 1.0) == pytest.approx(0.0137346, rel=1e-5)


@pytest.mark.parametrize("q", [2, 3, 5])
def test_bound_order_is_minus_two_plus_half_inverse_q(q):
    values = error_bound(q, np.array([100.0, 1000.0]), 0.5, 1.0, 1.0)
    assert np.log10(values[1] / values[0]) == pytest.approx(-2 + 1 / (2 * q))


def test_smaller_q_is_tighter_on_the_figure_range_and_reverses_far_beyond():
    n = np.arange(50, 1001)
    curves = np.array([error_bound(q, n, 0.5, 1.0, 1.0) for q in (2, 3, 4, 5)])
    assert np.all(np.diff(curves, axis=0) > 0)
    crossover = crossover_sample_size(2, 3, 0.5, 1.0, 1.0)
    assert error_bound(3, 10 * crossover, 0.5, 1.0, 1.0) < error_bound(2, 10 * crossover, 0.5, 1.0, 1.0)


def test_exact_remainder_is_below_the_bound_and_decays_like_n_squared():
    remainders = [abs(exact_remainder(1.0, 0.5, n)) for n in (200, 2000)]
    assert remainders[0] < error_bound(2, 200, 0.5, 1.0, 1.0)
    assert np.log10(remainders[1] / remainders[0]) == pytest.approx(-2.0, abs=0.05)


def test_summand_is_one_at_an_even_split_and_has_unit_modulus():
    values = summand(1.0, np.array([0.0, 0.5, 1.0]), 0.5)
    assert values[1] == pytest.approx(1.0)
    np.testing.assert_allclose(np.abs(values), 1.0)


@pytest.mark.parametrize("q, n", [(1, 100), (2, 0)])
def test_bound_rejects_bad_arguments(q, n):
    with pytest.raises(ValueError):
        error_bound(q, n, 0.5, 1.0, 1.0)
