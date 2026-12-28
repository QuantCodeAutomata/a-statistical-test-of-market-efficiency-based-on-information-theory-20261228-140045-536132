"""Test of market efficiency: p-values, critical information (Figure 5), size and power."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from data.generate_synthetic import bernoulli_sequences, markov_sequences
from src import config
from src.information import market_information
from src.market_test import critical_information, p_value
from src.reporting import claim_verdict, save_figure, save_metrics, save_table, verdict


def threshold_table() -> pd.DataFrame:
    """Critical information of the test for every p-value and n, against Figure 5."""
    rows = []
    for alpha, paper_row in zip(config.ALPHAS, config.EXP4_PAPER_THRESHOLDS):
        for n, paper in zip(config.EXP4_N_VALUES, paper_row):
            value = critical_information(alpha, config.EXP4_L, n)
            rows.append({
                "p_value": alpha, "n": n, "critical_information": value, "paper_figure5": paper,
                "verdict": verdict(value, paper, config.EXP4_PAPER_PRECISION),
            })
    return pd.DataFrame(rows)


def rejection_rates(n: int, replications: int, pi: float | None, rng: np.random.Generator) -> dict[float, float]:
    """Share of simulated series of n returns rejected at each level.

    ``pi`` None draws the efficient market; otherwise a Markov chain with
    P(1|1) = pi. Series are processed in chunks to bound memory.
    """
    rejected = np.zeros(len(config.ALPHAS))
    for start in range(0, replications, config.EXP4_CHUNK):
        paths = min(config.EXP4_CHUNK, replications - start)
        x = bernoulli_sequences(paths, n, rng) if pi is None else markov_sequences(paths, n, pi, rng)
        p_values = p_value(market_information(x, config.EXP4_L), config.EXP4_L, n)
        rejected += [(p_values < alpha).sum() for alpha in config.ALPHAS]
    return dict(zip(config.ALPHAS, rejected / replications))


def size_table(rng: np.random.Generator) -> pd.DataFrame:
    """Rejection rates under H0."""
    rows = []
    for n in config.EXP4_SIZE_N_VALUES:
        rates = rejection_rates(n, config.EXP4_SIZE_REPLICATIONS, None, rng)
        rows += [{"n": n, "nominal_level": alpha, "rejection_rate": rate} for alpha, rate in rates.items()]
    return pd.DataFrame(rows)


def power_table(rng: np.random.Generator) -> pd.DataFrame:
    """Rejection rates under first-order dependence."""
    rows = []
    for pi in config.EXP4_POWER_PI:
        rates = rejection_rates(config.EXP4_POWER_N, config.EXP4_POWER_REPLICATIONS, pi, rng)
        rows += [{"pi": pi, "n": config.EXP4_POWER_N, "nominal_level": alpha, "rejection_rate": rate}
                 for alpha, rate in rates.items()]
    return pd.DataFrame(rows)


def plot_thresholds() -> None:
    """Figure 5: critical information against n."""
    n_grid = np.arange(config.EXP4_CURVE_N_MIN, config.EXP4_CURVE_N_MAX + 1)
    figure, axis = plt.subplots(figsize=(8, 5))
    for alpha, paper in zip(config.ALPHAS, config.EXP4_PAPER_THRESHOLDS):
        curve = [critical_information(alpha, config.EXP4_L, int(n)) for n in n_grid]
        line, = axis.plot(n_grid, curve, label=f"p-value = {alpha:.1%}")
        axis.plot(config.EXP4_N_VALUES, paper, "o", color=line.get_color(), label=f"Figure 5 reading, {alpha:.1%}")
    axis.set_xlabel("number of returns n")
    axis.set_ylabel(r"critical $\hat I^2$ (bits)")
    axis.set_title("Figure 5: information rejecting market efficiency, L = 1")
    axis.legend(fontsize=8)
    axis.grid(True, alpha=0.3)
    save_figure(figure, "exp4_figure5_thresholds")


def plot_power(power: pd.DataFrame) -> None:
    """Rejection rate against the conditional probability of the Markov alternative."""
    figure, axis = plt.subplots(figsize=(7, 4.5))
    for alpha, group in power.groupby("nominal_level", sort=False):
        axis.plot(group.pi, group.rejection_rate, "o-", label=f"level {alpha:.1%}")
    axis.set_xlabel(r"$\pi = P(X_{t+1}=1 \mid X_t=1) = P(X_{t+1}=0 \mid X_t=0)$")
    axis.set_ylabel("rejection rate")
    axis.set_title(f"Power of the test, n = {config.EXP4_POWER_N}, L = {config.EXP4_L}")
    axis.legend()
    axis.grid(True, alpha=0.3)
    save_figure(figure, "exp4_power")


def monotone_power(power: pd.DataFrame) -> bool:
    """Whether the rejection rate never falls as |pi - 1/2| grows, at every level."""
    ordered = power.assign(distance=(power.pi - 0.5).abs().round(6))
    means = ordered.groupby(["nominal_level", "distance"]).rejection_rate.mean()
    return all(bool(np.all(np.diff(group.to_numpy()) > 0)) for _, group in means.groupby("nominal_level"))


def main() -> None:
    """Compute thresholds, size and power and write the outputs."""
    rng = np.random.default_rng(config.SEED)
    thresholds = threshold_table()
    size = size_table(rng)
    power = power_table(rng)

    wide = thresholds.pivot(index="n", columns="p_value", values="critical_information")
    scaled = wide.mul(wide.index, axis=0)
    inverse_n = bool(np.allclose(scaled, scaled.iloc[0]))
    ordered = bool(np.all(wide[0.001] > wide[0.01]) and np.all(wide[0.01] > wide[0.05]))
    comparison = pd.DataFrame(
        [{"quantity": f"Figure 5: critical information, p-value {r.p_value:.1%}, n = {r.n}",
          "paper": f"{r.paper_figure5:.3f}", "replication": f"{r.critical_information:.4f}",
          "verdict": r.verdict} for r in thresholds.itertuples()]
        + [{"quantity": "Critical information falls like 1/n", "paper": "decreasing in n",
            "replication": "n times threshold is constant" if inverse_n else "no",
            "verdict": claim_verdict(inverse_n)},
           {"quantity": "A smaller p-value requires more information", "paper": "0.1% above 1% above 5%",
            "replication": "yes" if ordered else "no", "verdict": claim_verdict(ordered)}]
    )

    save_table(thresholds, "exp4_thresholds")
    save_table(size, "exp4_size")
    save_table(power, "exp4_power")
    save_table(comparison, "exp4_comparison")
    save_metrics({
        "seed": config.SEED,
        "size_replications": config.EXP4_SIZE_REPLICATIONS,
        "power_replications": config.EXP4_POWER_REPLICATIONS,
        "power_increases_with_dependence": monotone_power(power),
        "verdict_counts": thresholds.verdict.value_counts().to_dict(),
    }, "exp4_metrics")
    plot_thresholds()
    plot_power(power)
    print(thresholds.to_string(index=False))
    print(size.to_string(index=False))
    print(power.to_string(index=False))
    print("monotone power", monotone_power(power))


if __name__ == "__main__":
    main()
