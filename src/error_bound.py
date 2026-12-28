"""Summand approximation of the characteristic function (paper Theorem 2)."""

from math import comb, factorial

import numpy as np
from scipy.special import xlogy
from scipy.stats import binom


def lah_number(n: int, k: int) -> int:
    """Lah number L(n, k) = C(n-1, k-1) n! / k!."""
    return comb(n - 1, k - 1) * factorial(n) // factorial(k)


def error_bound(q: int, n_j: np.ndarray, p_j: float, t: float, epsilon: float) -> np.ndarray:
    """Upper bound of |R(t, n_j)| (paper equation (10))."""
    if q < 2:
        raise ValueError("q must be an integer of at least 2")
    n_j = np.asarray(n_j, dtype=float)
    if np.any(n_j <= 0):
        raise ValueError("n_j must be positive")
    ratio = abs(2**5 * t * p_j / (15.0 * np.log(2.0)))
    series = sum(ratio**l * lah_number(4, l) / (5 * q * l - 1) ** (1.0 / q) for l in range(1, 5))
    constant = epsilon / 96.0 * (q - 1) ** (1.0 - 1.0 / q) * (4 * q - 1) ** 3 * series
    return constant * n_j ** (-2.0 + 1.0 / (2.0 * q))


def summand(t: float, x: np.ndarray, p_j: float) -> np.ndarray:
    """g_j(t, x) = exp(i t [p x log2(p x) + p (1-x) log2(p (1-x)) - p log2(p/2)])."""
    x = np.asarray(x, dtype=float)
    phase = (xlogy(p_j * x, p_j * x) + xlogy(p_j * (1 - x), p_j * (1 - x)) - xlogy(p_j, p_j / 2)) / np.log(2.0)
    return np.exp(1j * t * phase)


def exact_remainder(t: float, p_j: float, n_j: int) -> complex:
    """R(t, n_j) = E[g_j(t, X/n_j)] - 1 - i t p / (2 ln(2) n_j), X ~ Binomial(n_j, 1/2).

    The expectation is the finite sum over the binomial support, so it carries
    no Monte Carlo error.
    """
    j = np.arange(n_j + 1)
    weights = binom.pmf(j, n_j, 0.5)
    # expm1 keeps precision: g_j is within O(1/n_j) of one where the mass lies.
    phase = np.angle(summand(t, j / n_j, p_j))
    expectation_minus_one = np.sum(weights * np.expm1(1j * phase))
    return complex(expectation_minus_one - 1j * t * p_j / (2.0 * np.log(2.0) * n_j))


def crossover_sample_size(q_low: int, q_high: int, p_j: float, t: float, epsilon: float) -> float:
    """n_j above which the bound with ``q_high`` falls below the one with ``q_low``."""
    ratio = error_bound(q_high, 1, p_j, t, epsilon) / error_bound(q_low, 1, p_j, t, epsilon)
    return float(ratio ** (1.0 / (1.0 / (2 * q_low) - 1.0 / (2 * q_high))))
