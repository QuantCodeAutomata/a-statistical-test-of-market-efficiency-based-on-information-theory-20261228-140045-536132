"""Exact and asymptotic first moment of the estimator under the EMH."""

import numpy as np
from scipy.special import xlogy
from scipy.stats import binom


def exact_first_moment(p: np.ndarray, n_i: np.ndarray) -> float:
    """E[I_hat^{L+1} | E] (paper Proposition 2 with r = 1).

    E[I | E] = 1 + sum_i p_i 2^(1-n_i) sum_j C(n_i, j) (j/n_i) log2(j/n_i),
    where E is the event {p_hat_i = p_i, pi_i = 1/2 for all i}. C(n, j) 2^-n is
    evaluated as the Binomial(n, 1/2) probability to avoid overflow.
    """
    p = np.asarray(p, dtype=float)
    n_i = np.asarray(n_i)
    if p.shape != n_i.shape or not np.isclose(p.sum(), 1.0):
        raise ValueError("p and n_i must align and p must sum to one")
    total = 1.0
    for p_i, count in zip(p, n_i):
        if p_i == 0:
            continue
        if count < 1:
            raise ValueError("a prefix with positive probability needs n_i >= 1")
        j = np.arange(int(count) + 1)
        ratio = j / count
        inner = np.sum(binom.pmf(j, int(count), 0.5) * xlogy(ratio, ratio)) / np.log(2.0)
        total += p_i * 2.0 * inner
    return float(total)


def asymptotic_mean(L: int, n: np.ndarray) -> np.ndarray:
    """Mean k*theta = 2^(L-1) / (ln(2) n) of the asymptotic gamma law (Section 3.2.2)."""
    return 2.0 ** (L - 1) / (np.log(2.0) * np.asarray(n, dtype=float))
