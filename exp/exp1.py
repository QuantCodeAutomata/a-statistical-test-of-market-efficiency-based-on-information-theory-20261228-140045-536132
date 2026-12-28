"""Market information estimator: Theorem 1, Proposition 2 and the bias under the EMH."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from data.generate_synthetic import bernoulli_sequences, conditional_suffix_counts, markov_sequences
from src import config
from src.information import empirical_probabilities, entropies, information_from_probabilities
from src.moments import asymptotic_mean, exact_first_moment
from src.reporting import claim_verdict, save_figure, save_metrics, save_table
from src.symbolic import prefix_suffix_counts


def all_binary_series(n: int) -> np.ndarray:
    """Every binary series of n returns, shape (2^n, n)."""
    codes = np.arange(2**n)[:, None]
    return ((codes >> np.arange(n - 1, -1, -1)) & 1).astype(np.int8)


def check_theorem1(x: np.ndarray, L: int, sample: str) -> dict:
    """Sign of I_hat = H* - H and equivalence of I_hat = 0 with pi_hat = 1/2."""
    n_i, m_i = prefix_suffix_counts(x, L)
    p_hat, pi_hat = empirical_probabilities(n_i, m_i)
    information = information_from_probabilities(p_hat, pi_hat)
    _, h_full, h_star = entropies(p_hat, pi_hat)
    zero = information == 0.0
    all_half = np.all(2 * m_i == n_i, axis=-1)  # integer test; holds trivially where n_i = 0
    return {
        "sample": sample,
        "L": L,
        "returns": x.shape[-1],
        "series": x.shape[0],
        "min_information": float(information.min()),
        "series_with_zero_information": int(zero.sum()),
        "series_with_all_pi_half": int(all_half.sum()),
        "equivalence_violations": int(np.sum(zero != all_half)),
        "max_abs_gap_to_entropy_difference": float(np.max(np.abs(information - (h_star - h_full)))),
    }


def theorem1_study(rng: np.random.Generator) -> pd.DataFrame:
    """Theorem 1 on every short binary series and on random dependent series."""
    persistence = rng.random((config.EXP1_RANDOM_PATHS, 1))
    dependent = markov_sequences(config.EXP1_RANDOM_PATHS, config.EXP1_RANDOM_LENGTH, persistence, rng)
    rows = []
    for L in (config.EXP1_L, *config.EXP1_EXTRA_L):
        # An even number of pairs lets every pi_hat_i equal 1/2, so I_hat = 0 occurs.
        exhaustive = all_binary_series(config.EXP1_EXHAUSTIVE_PAIRS + L)
        rows.append(check_theorem1(exhaustive, L, "all series"))
        rows.append(check_theorem1(dependent, L, "random Markov chains"))
    return pd.DataFrame(rows)


def moment_case(L: int, n_i: np.ndarray, rng: np.random.Generator) -> dict:
    """Exact and Monte Carlo first moment of I_hat conditional on the event E."""
    pairs = int(n_i.sum())
    p = n_i / pairs
    counts = conditional_suffix_counts(n_i, config.EXP1_MC_REPLICATIONS, rng)
    draws = information_from_probabilities(p, counts / n_i)
    exact = exact_first_moment(p, n_i)
    standard_error = float(draws.std(ddof=1) / np.sqrt(draws.size))
    asymptotic = float(asymptotic_mean(L, pairs))
    return {
        "L": L,
        "pairs_n": pairs,
        "prefix_counts": " ".join(str(c) for c in n_i),
        "exact_mean": exact,
        "monte_carlo_mean": float(draws.mean()),
        "monte_carlo_se": standard_error,
        "z_score": float((draws.mean() - exact) / standard_error),
        "monte_carlo_min": float(draws.min()),
        "asymptotic_mean": asymptotic,
        "exact_over_asymptotic": exact / asymptotic,
    }


def moment_study(rng: np.random.Generator) -> pd.DataFrame:
    """Proposition 2 for uniform prefix probabilities and one non-uniform case."""
    cases = [(config.EXP1_L, n) for n in config.EXP1_N_VALUES]
    cases += [(L, n) for L in config.EXP1_EXTRA_L for n in config.EXP1_EXTRA_N_VALUES]
    rows = []
    for L, n in cases:
        assert n % 2**L == 0, "uniform prefix probabilities need n divisible by 2^L"
        rows.append(moment_case(L, np.full(2**L, n // 2**L), rng))
    rows.append(moment_case(2, np.array(config.EXP1_NONUNIFORM_COUNTS), rng))
    return pd.DataFrame(rows)


def plot_bias(moments: pd.DataFrame) -> None:
    """Log-log bias of the estimator against n for the L of the decay study."""
    main = moments.iloc[: len(config.EXP1_N_VALUES)]
    figure, axis = plt.subplots(figsize=(7, 4.5))
    axis.loglog(main.pairs_n, main.exact_mean, "o-", label="exact (Proposition 2)")
    axis.loglog(main.pairs_n, main.monte_carlo_mean, "x", ms=10, label="Monte Carlo mean")
    axis.loglog(main.pairs_n, main.asymptotic_mean, "--", label=r"$2^{L-1}/(n\,\ln 2)$")
    axis.set_xlabel("number of prefix-suffix pairs n")
    axis.set_ylabel(r"$E[\hat I^{(L+1)}\,|\,E]$ (bits)")
    axis.set_title(f"Bias of the market information estimator under the EMH, L = {config.EXP1_L}")
    axis.legend()
    axis.grid(True, which="both", alpha=0.3)
    save_figure(figure, "exp1_bias")


def main() -> None:
    """Run the study and write the tables, metrics and figure."""
    rng = np.random.default_rng(config.SEED)
    theorem1 = theorem1_study(rng)
    moments = moment_study(rng)
    decay = moments.iloc[: len(config.EXP1_N_VALUES)]
    slope = float(np.polyfit(np.log(decay.pairs_n), np.log(decay.exact_mean), 1)[0])
    zero_exact = int(theorem1.equivalence_violations.sum())

    comparison = pd.DataFrame([
        {"quantity": "Theorem 1: smallest I_hat over all series", "paper": ">= 0",
         "replication": f"{theorem1.min_information.min():.3g}",
         "verdict": claim_verdict(bool(theorem1.min_information.min() >= 0))},
        {"quantity": "Theorem 1: series where (I_hat = 0) differs from (all pi_hat = 1/2)", "paper": "0",
         "replication": str(zero_exact), "verdict": claim_verdict(zero_exact == 0)},
        {"quantity": "Proposition 2: largest |Monte Carlo - exact| in standard errors", "paper": "0 up to sampling error",
         "replication": f"{moments.z_score.abs().max():.2f}",
         "verdict": claim_verdict(bool(moments.z_score.abs().max() < 4.0))},
        {"quantity": "Section 3.1: smallest bias under the EMH (bits)", "paper": "> 0",
         "replication": f"{moments.exact_mean.min():.3g}",
         "verdict": claim_verdict(bool(moments.exact_mean.min() > 0))},
        {"quantity": "Bias decay: log-log slope of the exact mean on n", "paper": "-1 (asymptotically)",
         "replication": f"{slope:.3f}", "verdict": claim_verdict(abs(slope + 1.0) < 0.1)},
        {"quantity": f"Exact mean / asymptotic mean at n = {decay.pairs_n.iloc[-1]}", "paper": "1 (asymptotically)",
         "replication": f"{decay.exact_over_asymptotic.iloc[-1]:.4f}",
         "verdict": claim_verdict(abs(decay.exact_over_asymptotic.iloc[-1] - 1.0) < 0.1)},
    ])

    save_table(theorem1, "exp1_theorem1")
    save_table(moments, "exp1_moments")
    save_table(comparison, "exp1_comparison")
    save_metrics({
        "seed": config.SEED,
        "monte_carlo_replications": config.EXP1_MC_REPLICATIONS,
        "bias_loglog_slope": slope,
        "max_abs_z_score": float(moments.z_score.abs().max()),
        "min_information": float(theorem1.min_information.min()),
        "equivalence_violations": zero_exact,
    }, "exp1_metrics")
    plot_bias(moments)
    print(theorem1.to_string(index=False))
    print(moments.to_string(index=False))
    print(comparison.to_string(index=False))


if __name__ == "__main__":
    main()
