"""Shannon entropies and market information (paper Sections 2 and 3.1).

All logarithms are in base 2 and 0*log2(0) = 0 (``scipy.special.entr``).
"""

import numpy as np
from scipy.special import entr

from src.symbolic import prefix_suffix_counts

LN2 = np.log(2.0)


def binary_entropy(pi: np.ndarray) -> np.ndarray:
    """Entropy in bits of a Bernoulli(pi) suffix."""
    pi = np.asarray(pi, dtype=float)
    return (entr(pi) + entr(1.0 - pi)) / LN2


def information_from_probabilities(p: np.ndarray, pi: np.ndarray) -> np.ndarray:
    """I = H*^{L+1} - H^{L+1} for prefix probabilities p and suffix probabilities pi.

    Evaluated as sum_i p_i (1 - h(pi_i)), an identity with H* - H that is exactly
    zero when every pi_i = 1/2 and never negative in floating point. The last
    axis runs over the 2^L prefixes.
    """
    return np.sum(np.asarray(p, dtype=float) * (1.0 - binary_entropy(pi)), axis=-1)


def empirical_probabilities(n_i: np.ndarray, m_i: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """p_hat_i = n_i / pairs and pi_hat_i = m_i / n_i (0 where n_i = 0, weight p_hat_i = 0)."""
    n_i = np.asarray(n_i, dtype=float)
    m_i = np.asarray(m_i, dtype=float)
    if np.any(m_i < 0) or np.any(m_i > n_i):
        raise ValueError("counts must satisfy 0 <= m_i <= n_i")
    total = n_i.sum(axis=-1, keepdims=True)
    if np.any(total <= 0):
        raise ValueError("at least one prefix-suffix pair is required")
    pi_hat = np.divide(m_i, n_i, out=np.zeros_like(n_i), where=n_i > 0)
    return n_i / total, pi_hat


def entropies(p: np.ndarray, pi: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(H^L, H^{L+1}, H*^{L+1} = 1 + H^L) as defined in Section 2."""
    p = np.asarray(p, dtype=float)
    pi = np.asarray(pi, dtype=float)
    h_prefix = np.sum(entr(p), axis=-1) / LN2
    h_full = np.sum(entr(p * pi) + entr(p * (1.0 - pi)), axis=-1) / LN2
    return h_prefix, h_full, 1.0 + h_prefix


def information_from_counts(n_i: np.ndarray, m_i: np.ndarray) -> np.ndarray:
    """Estimator I_hat^{L+1} from prefix counts (Section 3.1)."""
    return information_from_probabilities(*empirical_probabilities(n_i, m_i))


def market_information(x: np.ndarray, L: int) -> np.ndarray:
    """I_hat^{L+1} of a binary series (scalar) or of a batch of series (paths,)."""
    return information_from_counts(*prefix_suffix_counts(x, L))
