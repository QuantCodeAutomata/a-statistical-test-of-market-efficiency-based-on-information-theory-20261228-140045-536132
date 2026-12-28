"""Synthetic binary return series and suffix counts for the simulation studies."""

import numpy as np


def bernoulli_sequences(paths: int, n: int, rng: np.random.Generator) -> np.ndarray:
    """iid fair Bernoulli series (the efficient market), shape (paths, n)."""
    return rng.integers(0, 2, size=(paths, n), dtype=np.int8)


def markov_sequences(paths: int, n: int, pi: float | np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """First-order chain with P(1|1) = pi and P(1|0) = 1 - pi, shape (paths, n).

    ``pi`` is one value or one per path, shape (paths, 1). The chain keeps its
    state with probability pi, and its stationary law is uniform, from which the
    first symbol is drawn.
    """
    if np.any(np.asarray(pi) < 0.0) or np.any(np.asarray(pi) > 1.0):
        raise ValueError("pi must lie in [0, 1]")
    steps = (rng.random((paths, n)) >= pi).astype(np.int8)
    steps[:, 0] = rng.integers(0, 2, size=paths)
    return np.bitwise_xor.accumulate(steps, axis=1)


def conditional_suffix_counts(n_i: np.ndarray, paths: int, rng: np.random.Generator) -> np.ndarray:
    """Counts j_i ~ Binomial(n_i, 1/2) of suffix 1 under the event E, shape (paths, 2^L)."""
    n_i = np.asarray(n_i)
    return rng.binomial(n_i, 0.5, size=(paths, n_i.size))
