import numpy as np
import pytest

from src.symbolic import binary_series, gray_prefixes, prefix_suffix_counts


def test_binary_series_marks_strict_increases_only():
    assert binary_series(np.array([10.0, 11.0, 11.0, 9.0, 9.5])).tolist() == [1, 0, 0, 1]


@pytest.mark.parametrize("prices", [np.array([1.0]), np.array([]), np.array([1.0, np.nan]), np.ones((2, 2))])
def test_binary_series_rejects_bad_input(prices):
    with pytest.raises(ValueError):
        binary_series(prices)


def test_three_return_prefixes_follow_the_paper_listing():
    words = ["".join(map(str, row)) for row in gray_prefixes(3)]
    assert words == ["000", "001", "011", "010", "110", "100", "101", "111"]


@pytest.mark.parametrize("L", [1, 2, 4])
def test_gray_code_neighbours_differ_in_one_return(L):
    prefixes = gray_prefixes(L)
    assert len({tuple(row) for row in prefixes}) == 2**L
    assert np.all(np.abs(np.diff(prefixes, axis=0)).sum(axis=1) == 1)


def test_counts_of_a_hand_checked_series():
    n_i, m_i = prefix_suffix_counts(np.array([1, 1, 0, 1, 1]), 1)
    assert n_i.tolist() == [1, 3]  # pairs: 11, 10, 01, 11
    assert m_i.tolist() == [1, 2]


def test_counts_of_longer_prefixes_use_gray_order():
    n_i, m_i = prefix_suffix_counts(np.array([1, 1, 0, 1, 1]), 2)
    assert n_i.tolist() == [0, 1, 1, 1]  # order 00, 01, 11, 10
    assert m_i.tolist() == [0, 1, 0, 1]


def test_batch_counts_match_single_series():
    x = np.random.default_rng(0).integers(0, 2, size=(5, 37))
    n_batch, m_batch = prefix_suffix_counts(x, 3)
    for row, n_i, m_i in zip(x, n_batch, m_batch):
        single = prefix_suffix_counts(row, 3)
        np.testing.assert_array_equal(n_i, single[0])
        np.testing.assert_array_equal(m_i, single[1])
    assert np.all(n_batch.sum(axis=1) == 34)


@pytest.mark.parametrize("x, L", [([0, 1], 2), ([0, 2, 1], 1), ([0, 1, 1], 0)])
def test_counts_reject_bad_input(x, L):
    with pytest.raises(ValueError):
        prefix_suffix_counts(np.array(x), L)
