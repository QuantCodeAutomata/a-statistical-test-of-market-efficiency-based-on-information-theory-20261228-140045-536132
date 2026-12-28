"""Asymptotic gamma distribution of the estimator under the EMH (Section 3.2.2, Figures 2-4)."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from data.generate_synthetic import bernoulli_sequences
from src import config
from src.information import market_information
from src.market_test import first_valid_size, ks_critical_value, ks_test, null_distribution
from src.reporting import claim_verdict, save_figure, save_metrics, save_table, verdict


def simulate_information(L: int, n: int, paths: int, rng: np.random.Generator) -> np.ndarray:
    """I_hat^{L+1} of ``paths`` efficient-market series of n returns."""
    return market_information(bernoulli_sequences(paths, n, rng), L)


def distribution_case(L: int, n: int, points: tuple[float, ...], paper_cdf: tuple[float, ...],
                      figure_name: str, title: str, rng: np.random.Generator) -> tuple[pd.DataFrame, dict]:
    """Simulated against asymptotic distribution for one (L, n): table, summary and figure."""
    information = simulate_information(L, n, config.EXP3_TRAJECTORIES, rng)
    gamma = null_distribution(L, n)
    rows = []
    for point, paper in zip(points, paper_cdf):
        simulated = float(np.mean(information <= point))
        rows.append({
            "L": L, "n": n, "information_bits": point,
            "simulated_cdf": simulated, "gamma_cdf": float(gamma.cdf(point)),
            "paper_figure_cdf": paper, "verdict": verdict(simulated, paper),
        })
    statistic, p_value = ks_test(information, L, n)
    summary = {
        "L": L, "n": n, "trajectories": config.EXP3_TRAJECTORIES,
        "simulated_mean": float(information.mean()), "gamma_mean": float(gamma.mean()),
        "simulated_variance": float(information.var(ddof=1)), "gamma_variance": float(gamma.var()),
        "ks_statistic": statistic, "ks_p_value": p_value,
    }
    plot_distribution(information, gamma, title, figure_name)
    return pd.DataFrame(rows), summary


def plot_distribution(information: np.ndarray, gamma: object, title: str, name: str) -> None:
    """PDF and CDF of the simulated estimator over the asymptotic gamma law."""
    grid = np.linspace(0.0, float(gamma.ppf(0.995)), 400)
    figure, (pdf_axis, cdf_axis) = plt.subplots(1, 2, figsize=(12, 4.5))
    pdf_axis.hist(information, bins=40, range=(0.0, grid[-1]), density=True, alpha=0.5, label="simulated")
    pdf_axis.plot(grid, gamma.pdf(grid), "k", label="asymptotic gamma")
    pdf_axis.set_ylabel("probability density")
    ordered = np.sort(information)
    cdf_axis.step(ordered, np.arange(1, ordered.size + 1) / ordered.size, where="post", label="simulated")
    cdf_axis.plot(grid, gamma.cdf(grid), "k--", label="asymptotic gamma")
    cdf_axis.set_xlim(0.0, grid[-1])
    cdf_axis.set_ylabel("cumulative probability")
    for axis in (pdf_axis, cdf_axis):
        axis.set_xlabel(r"$\hat I^{(L+1)}$ (bits)")
        axis.legend()
        axis.grid(True, alpha=0.3)
    figure.suptitle(title)
    save_figure(figure, name)


def ks_study(rng: np.random.Generator, extra_returns: int = 0) -> np.ndarray:
    """KS statistics, shape (replications, len(EXP3_KS_N_VALUES)).

    The first replication is the single 1000-trajectory study plotted against
    Figure 4; the others measure its sampling variation. ``extra_returns``
    lengthens every series beyond n: with L extra returns there are n
    prefix-suffix pairs instead of n - L.
    """
    statistics = np.empty((config.EXP3_KS_REPLICATIONS, len(config.EXP3_KS_N_VALUES)))
    for r in range(config.EXP3_KS_REPLICATIONS):
        for k, n in enumerate(config.EXP3_KS_N_VALUES):
            information = simulate_information(
                config.EXP3_KS_L, n + extra_returns, config.EXP3_TRAJECTORIES, rng)
            statistics[r, k] = ks_test(information, config.EXP3_KS_L, n)[0]
    return statistics


def ks_table(statistics: np.ndarray) -> pd.DataFrame:
    """One row per n: first study, quantiles over replications and pass rate at 5%."""
    critical = ks_critical_value(config.ALPHAS[0], config.EXP3_TRAJECTORIES)
    return pd.DataFrame({
        "n": config.EXP3_KS_N_VALUES,
        "ks_first_study": statistics[0],
        "ks_median": np.median(statistics, axis=0),
        "ks_quantile_05": np.quantile(statistics, 0.05, axis=0),
        "ks_quantile_95": np.quantile(statistics, 0.95, axis=0),
        "share_of_studies_accepted_at_5pct": (statistics < critical).mean(axis=0),
    })


def plot_ks(table: pd.DataFrame, critical: dict[float, float]) -> None:
    """Figure 4: KS statistic against n with the critical lines."""
    figure, axis = plt.subplots(figsize=(8, 5))
    axis.plot(table.n, table.ks_first_study, "o-", label="one study of 1000 trajectories")
    axis.plot(table.n, table.ks_median, "s--", label="median over repeated studies")
    axis.fill_between(table.n, table.ks_quantile_05, table.ks_quantile_95, alpha=0.2, label="5%-95% range")
    for style, (alpha, value) in zip(("-", "--", ":"), critical.items()):
        axis.axhline(value, color="grey", ls=style, label=f"critical value, p = {alpha:.1%}")
    axis.set_xscale("log")
    axis.set_xlabel("number of returns n")
    axis.set_ylabel("Kolmogorov-Smirnov statistic")
    axis.set_title("Figure 4: distance to Gamma(1, 1/(n ln 2)), L = 1")
    axis.legend(fontsize=8)
    axis.grid(True, which="both", alpha=0.3)
    save_figure(figure, "exp3_figure4_ks")


def ks_comparison(table: pd.DataFrame, valid: dict[str, int | None]) -> list[dict]:
    """Rows comparing the KS study with the readings of Figure 4 and Section 3.2.2."""
    first = table.set_index("n").ks_first_study
    rows = [
        {"quantity": f"KS statistic at n = {n} (L = 1)", "paper": f"{paper}",
         "replication": f"{first[n]:.4f}", "verdict": verdict(first[n], paper)}
        for n, paper in config.EXP3_PAPER_KS_SMALL_N
    ]
    low, high = config.EXP3_PAPER_KS_LARGE_RANGE
    for label, column in (("one study", "ks_first_study"), ("median of repeated studies", "ks_median")):
        large = table.set_index("n")[column]
        large = large[large.index >= config.EXP3_PAPER_KS_LARGE_N]
        inside = int(large.round(3).between(low, high).sum())
        rows.append({
            "quantity": f"KS statistic for n >= {config.EXP3_PAPER_KS_LARGE_N}, {label}",
            "paper": f"{low}-{high}",
            "replication": f"{large.min():.4f}-{large.max():.4f} ({inside} of {large.size} inside)",
            "verdict": "reproduced" if inside == large.size else verdict(large.median(), (low + high) / 2),
        })
    size = valid["median_below_5pct"]
    rows.append({
        "quantity": "Smallest n from which the gamma law is accepted at 5% (L = 1)",
        "paper": f"about {config.EXP3_PAPER_VALID_N}", "replication": f"{size}",
        "verdict": "not reproduced" if size is None else verdict(size, config.EXP3_PAPER_VALID_N),
    })
    return rows


def main() -> None:
    """Run the simulations and write the tables, metrics and figures."""
    rng = np.random.default_rng(config.SEED)
    case_a, summary_a = distribution_case(
        config.EXP3_CASE_A_L, config.EXP3_CASE_A_N, config.EXP3_CDF_POINTS_A, config.EXP3_PAPER_CDF_A,
        "exp3_figure2_L1_n100", "Figure 2: L = 1, n = 100", rng)
    case_b, summary_b = distribution_case(
        config.EXP3_CASE_B_L, config.EXP3_CASE_B_N, config.EXP3_CDF_POINTS_B, config.EXP3_PAPER_CDF_B,
        "exp3_figure3_L2_n4000", "Figure 3: L = 2, n = 4000", rng)

    statistics = ks_study(rng)
    table = ks_table(statistics)
    n_pairs = ks_study(rng, extra_returns=config.EXP3_KS_L)
    table["ks_median_with_n_pairs"] = np.median(n_pairs, axis=0)
    critical = {alpha: ks_critical_value(alpha, config.EXP3_TRAJECTORIES) for alpha in config.ALPHAS}
    valid = {
        "first_study_below_5pct": first_valid_size(config.EXP3_KS_N_VALUES, statistics[0], critical[0.05]),
        "first_study_below_1pct": first_valid_size(config.EXP3_KS_N_VALUES, statistics[0], critical[0.01]),
        "median_below_5pct": first_valid_size(config.EXP3_KS_N_VALUES, table.ks_median.to_numpy(), critical[0.05]),
        "median_below_1pct": first_valid_size(config.EXP3_KS_N_VALUES, table.ks_median.to_numpy(), critical[0.01]),
    }

    rows = []
    for label, case in (("Figure 2", case_a), ("Figure 3", case_b)):
        rows += [
            {"quantity": f"{label}: CDF at {r.information_bits:g} bits", "paper": f"{r.paper_figure_cdf:.2f}",
             "replication": f"{r.simulated_cdf:.3f}", "verdict": r.verdict}
            for r in case.itertuples()
        ]
    for label, summary in (("Figure 2", summary_a), ("Figure 3", summary_b)):
        rows.append({
            "quantity": f"{label}: simulated law matches the gamma law (KS p-value)", "paper": "curves superposed",
            "replication": f"KS {summary['ks_statistic']:.4f}, p = {summary['ks_p_value']:.3f}",
            "verdict": claim_verdict(summary["ks_p_value"] > config.ALPHAS[0]),
        })
    rows += ks_comparison(table, valid)
    comparison = pd.DataFrame(rows)

    save_table(pd.concat([case_a, case_b]), "exp3_cdf")
    save_table(pd.DataFrame([summary_a, summary_b]), "exp3_distribution_summary")
    save_table(table, "exp3_ks")
    save_table(comparison, "exp3_comparison")
    save_metrics({
        "seed": config.SEED,
        "ks_replications": config.EXP3_KS_REPLICATIONS,
        "ks_critical_values": {str(alpha): value for alpha, value in critical.items()},
        "first_valid_n": valid,
        "first_valid_n_with_n_pairs_median_below_5pct": first_valid_size(
            config.EXP3_KS_N_VALUES, table.ks_median_with_n_pairs.to_numpy(), critical[0.05]),
    }, "exp3_metrics")
    plot_ks(table, critical)
    print(pd.DataFrame([summary_a, summary_b]).to_string(index=False))
    print(table.to_string(index=False))
    print(valid, critical)
    print(comparison.to_string(index=False))


if __name__ == "__main__":
    main()
