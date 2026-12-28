"""Binary symbolic representation of price series (paper Section 2)."""

import numpy as np

# Ordering of the 3-return prefixes exactly as listed in Section 2.
_PAPER_ORDER_L3: tuple[str, ...] = ("000", "001", "011", "010", "110", "100", "101", "111")


def binary_series(prices: np.ndarray) -> np.ndarray:
    """X_i = 1{P_i - P_{i-1} > 0} for i = 1..n from n+1 consecutive prices."""
    prices = np.asarray(prices, dtype=float)
    if prices.ndim != 1 or prices.size < 2:
        raise ValueError("prices must be a 1-D array with at least two values")
    if not np.all(np.isfinite(prices)):
        raise ValueError("prices must be finite")
    return (np.diff(prices) > 0).astype(np.int8)


def gray_prefixes(L: int) -> np.ndarray:
    """The 2^L prefixes G_i^L in Gray-code order, shape (2^L, L)."""
    if L < 1:
        raise ValueError("L must be a positive integer")
    if L == 3:
        words = list(_PAPER_ORDER_L3)
    else:
        words = [format(i ^ (i >> 1), f"0{L}b") for i in range(2**L)]
    return np.array([[int(bit) for bit in word] for word in words], dtype=np.int8)


def prefix_suffix_counts(x: np.ndarray, L: int) -> tuple[np.ndarray, np.ndarray]:
    """Counts of each prefix (n_i) and of prefix followed by 1 (m_i).

    ``x`` is one binary series of shape (n,) or a batch of shape (paths, n). The
    n - L prefix-suffix pairs (X_t..X_{t+L-1}, X_{t+L}) are counted; outputs
    have shape (2^L,) or (paths, 2^L), ordered as ``gray_prefixes(L)``.
    """
    x = np.asarray(x)
    batch = np.atleast_2d(x)
    if batch.ndim != 2 or not np.isin(batch, (0, 1)).all():
        raise ValueError("x must be a binary array of shape (n,) or (paths, n)")
    paths, n = batch.shape
    pairs = n - L
    if L < 1 or pairs < 1:
        raise ValueError(f"need 1 <= L < n, got L={L}, n={n}")

    codes = np.zeros((paths, pairs), dtype=np.int64)
    for k in range(L):
        codes = 2 * codes + batch[:, k : k + pairs]
    states = 2**L
    flat = (codes + states * np.arange(paths)[:, None]).ravel()
    n_i = np.bincount(flat, minlength=states * paths)
    m_i = np.bincount(flat, weights=batch[:, L:].ravel(), minlength=states * paths)
    order = gray_prefixes(L) @ (2 ** np.arange(L - 1, -1, -1))
    n_i = n_i.reshape(paths, states)[:, order]
    m_i = m_i.astype(np.int64).reshape(paths, states)[:, order]
    if x.ndim == 1:
        return n_i[0], m_i[0]
    return n_i, m_i
