"""Statistical test of market efficiency (paper Sections 3.2.2 and 3.3).

H0: pi_i^L = 1/2 for every prefix of non-zero probability, i.e. I^{L+1} = 0.
Under H0, I_hat^{L+1} is asymptotically Gamma(2^(L-1), 1/(ln(2) n)).
"""

import numpy as np
from scipy import stats


def null_distribution(L: int, n: int) -> stats.rv_continuous:
    """Frozen asymptotic law of I_hat^{L+1} (shape-scale parametrisation)."""
    if L < 1 or n < 1:
        raise ValueError("L and n must be positive")
    return stats.gamma(a=2 ** (L - 1), scale=1.0 / (np.log(2.0) * n))


def p_value(information: np.ndarray, L: int, n: int) -> np.ndarray:
    """One-sided p-value P(Gamma >= I_hat)."""
    return null_distribution(L, n).sf(information)


def critical_information(alpha: float, L: int, n: int) -> float:
    """Information level whose p-value equals alpha."""
    if not 0 < alpha < 1:
        raise ValueError("alpha must lie in (0, 1)")
    return float(null_distribution(L, n).isf(alpha))


def rejection_rate(information: np.ndarray, L: int, n: int, alpha: float) -> float:
    """Share of observations whose p-value is below alpha."""
    information = np.asarray(information, dtype=float)
    if information.size == 0:
        raise ValueError("information is empty")
    return float(np.mean(p_value(information, L, n) < alpha))


def ks_test(information: np.ndarray, L: int, n: int) -> tuple[float, float]:
    """One-sample Kolmogorov-Smirnov statistic and p-value against the null law."""
    result = stats.kstest(information, null_distribution(L, n).cdf)
    return float(result.statistic), float(result.pvalue)


def ks_critical_value(alpha: float, sample_size: int) -> float:
    """Kolmogorov-Smirnov statistic whose exact p-value equals alpha."""
    return float(stats.kstwo.isf(alpha, sample_size))


def first_valid_size(n_values: tuple[int, ...], statistics: np.ndarray, critical: float) -> int | None:
    """Smallest n from which every KS statistic on the increasing grid stays below ``critical``."""
    above = np.flatnonzero(np.asarray(statistics) >= critical)
    start = 0 if above.size == 0 else above[-1] + 1
    return int(n_values[start]) if start < len(n_values) else None
