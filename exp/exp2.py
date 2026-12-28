"""Error bound of the summand approximation (Theorem 2, equation (10), Figure 1)."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src import config
from src.error_bound import crossover_sample_size, error_bound, exact_remainder
from src.reporting import claim_verdict, save_figure, save_metrics, save_table, verdict


def bound(q: int, n_j: np.ndarray) -> np.ndarray:
    """Equation (10) at the parameters of Figure 1."""
    return error_bound(q, n_j, config.EXP2_P, config.EXP2_T, config.EXP2_EPSILON)


def bound_table() -> pd.DataFrame:
    """Bound, paper reading, exact remainder and leading term for each (q, n_j)."""
    rows = []
    for q, paper_row in zip(config.EXP2_Q_VALUES, config.EXP2_PAPER_BOUNDS):
        for n_j, paper in zip(config.EXP2_N_VALUES, paper_row):
            value = float(bound(q, n_j))
            remainder = abs(exact_remainder(config.EXP2_T, config.EXP2_P, n_j))
            rows.append({
                "q": q,
                "n_j": n_j,
                "bound": value,
                "paper_figure1": paper,
                "exact_abs_remainder": remainder,
                "leading_term": config.EXP2_T * config.EXP2_P / (2 * np.log(2) * n_j),
                "verdict": verdict(value, paper, config.EXP2_PAPER_PRECISION),
            })
    return pd.DataFrame(rows)


def plot_bounds(n_grid: np.ndarray, remainder: np.ndarray) -> None:
    """Figure 1 on linear axes and the same curves on log-log axes."""
    figure, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    for axis in axes:
        for q in config.EXP2_Q_VALUES:
            axis.plot(n_grid, bound(q, n_grid), label=f"bound, q = {q}")
        axis.set_xlabel(r"$n_j$")
        axis.set_ylabel("upper bound of |R(t, n_j)|")
    axes[0].set_title("Figure 1: bound of equation (10), p = 1/2, t = 1")
    leading = config.EXP2_T * config.EXP2_P / (2 * np.log(2) * n_grid)
    axes[1].plot(n_grid, leading, "k--", label="leading term t p / (2 n ln 2)")
    axes[1].plot(n_grid, remainder, "k:", label="exact |R(t, n_j)|")
    axes[1].set_xscale("log")
    axes[1].set_yscale("log")
    axes[1].set_title("log-log scale")
    for axis in axes:
        axis.legend(fontsize=8)
        axis.grid(True, alpha=0.3)
    save_figure(figure, "exp2_figure1")


def main() -> None:
    """Evaluate the bound and write the tables, metrics and figure."""
    table = bound_table()
    n_grid = np.arange(config.EXP2_CURVE_N_MIN, config.EXP2_CURVE_N_MAX + 1)
    remainder = np.array([abs(exact_remainder(config.EXP2_T, config.EXP2_P, int(n))) for n in n_grid])
    curves = np.array([bound(q, n_grid) for q in config.EXP2_Q_VALUES])
    ordered = bool(np.all(np.diff(curves, axis=0) > 0))

    crossovers = pd.DataFrame([
        {
            "q_low": config.EXP2_Q_VALUES[0],
            "q_high": q,
            "n_j_above_which_q_high_bound_is_smaller": crossover_sample_size(
                config.EXP2_Q_VALUES[0], q, config.EXP2_P, config.EXP2_T, config.EXP2_EPSILON),
        }
        for q in config.EXP2_Q_VALUES[1:]
    ])
    exponents = {
        q: float(np.polyfit(np.log(n_grid), np.log(bound(q, n_grid)), 1)[0]) for q in config.EXP2_Q_VALUES
    }
    remainder_slope = float(np.polyfit(np.log(n_grid), np.log(remainder), 1)[0])
    below = bool(np.all(remainder <= bound(config.EXP2_Q_VALUES[0], n_grid)))
    first_crossover = float(crossovers.n_j_above_which_q_high_bound_is_smaller.min())

    comparison = pd.DataFrame([
        {"quantity": f"q = 2 has the smallest bound on n_j in [{n_grid[0]}, {n_grid[-1]}]", "paper": "yes",
         "replication": "yes" if ordered else "no", "verdict": claim_verdict(ordered)},
        {"quantity": "Lower q gives a lower bound for every n_j", "paper": "regardless of n_j",
         "replication": f"ordering reverses above n_j = {first_crossover:.3g}",
         "verdict": claim_verdict(bool(np.isinf(first_crossover)))},
        {"quantity": "Order of the q = 2 bound in n_j", "paper": "-1.75",
         "replication": f"{exponents[2]:.4f}", "verdict": verdict(exponents[2], -1.75)},
        {"quantity": "Bound decays faster than the n_j^-1 leading term", "paper": "yes",
         "replication": "yes" if exponents[2] < -1 else "no", "verdict": claim_verdict(exponents[2] < -1)},
    ])

    save_table(table, "exp2_bounds")
    save_table(crossovers, "exp2_crossovers")
    save_table(comparison, "exp2_comparison")
    save_metrics({
        "bound_exponents": {str(q): value for q, value in exponents.items()},
        "exact_remainder_loglog_slope": remainder_slope,
        "exact_remainder_below_q2_bound_on_grid": below,
        "verdict_counts": table.verdict.value_counts().to_dict(),
    }, "exp2_metrics")
    plot_bounds(n_grid, remainder)
    print(table.to_string(index=False))
    print(crossovers.to_string(index=False))
    print(comparison.to_string(index=False))
    print("remainder slope", remainder_slope, "below q=2 bound", below)


if __name__ == "__main__":
    main()
