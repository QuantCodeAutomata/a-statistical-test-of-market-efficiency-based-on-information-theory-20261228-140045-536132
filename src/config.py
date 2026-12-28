"""Experiment parameters (Brouty and Garcin, 2022, arXiv:2208.11976)."""

from pathlib import Path

# Shared
SEED: int = 20220825  # random seed; not specified in the paper
RESULTS_DIR: Path = Path(__file__).resolve().parents[1] / "results"  # output folder
ALPHAS: tuple[float, ...] = (0.05, 0.01, 0.001)  # test p-values; Figures 4-6

# Experiment 1: estimator, Theorem 1 and Proposition 2
EXP1_L: int = 1  # prefix length (returns) for the bias study; Section 4 uses L=1
EXP1_N_VALUES: tuple[int, ...] = (50, 100, 200, 500, 1000, 2000)  # pairs; not specified in the paper
EXP1_EXTRA_L: tuple[int, ...] = (2, 3)  # further prefix lengths for Proposition 2; not specified in the paper
EXP1_EXTRA_N_VALUES: tuple[int, ...] = (200, 1000)  # pairs for EXP1_EXTRA_L; not specified in the paper
EXP1_NONUNIFORM_COUNTS: tuple[int, ...] = (10, 20, 30, 40)  # n_i for an L=2 case with unequal p_i; not specified in the paper
EXP1_MC_REPLICATIONS: int = 100_000  # Monte Carlo draws under event E; not specified in the paper
EXP1_EXHAUSTIVE_LENGTH: int = 16  # returns; every binary series of this length checks Theorem 1; not specified in the paper
EXP1_RANDOM_PATHS: int = 10_000  # random dependent series checking Theorem 1; not specified in the paper
EXP1_RANDOM_LENGTH: int = 100  # returns per random series; not specified in the paper

# Experiment 2: Theorem 2 error bound (Figure 1)
EXP2_Q_VALUES: tuple[int, ...] = (2, 3, 4, 5)  # Hoelder exponent q; Figure 1
EXP2_N_VALUES: tuple[int, ...] = (200, 400, 600, 800, 1000)  # n_j; Figure 1
EXP2_P: float = 0.5  # p_j^L; Figure 1
EXP2_T: float = 1.0  # characteristic-function argument t; Figure 1
EXP2_EPSILON: float = 1.0  # asymptotic value of epsilon; Section 3.2.1
EXP2_CURVE_N_MIN: int = 50  # smallest n_j of the plotted curves; not specified in the paper
EXP2_CURVE_N_MAX: int = 1000  # largest n_j of the plotted curves; Figure 1
# Figure 1 values at EXP2_N_VALUES, read from the plot, one tuple per q in EXP2_Q_VALUES
EXP2_PAPER_BOUNDS: tuple[tuple[float, ...], ...] = (
    (0.02, 0.01, 0.00, 0.00, 0.00),
    (0.07, 0.02, 0.01, 0.00, 0.00),
    (0.26, 0.07, 0.03, 0.01, 0.01),
    (0.72, 0.19, 0.09, 0.05, 0.03),
)
EXP2_PAPER_PRECISION: float = 0.01  # one unit of the last digit of a plot reading

# Experiment 3: asymptotic gamma distribution (Figures 2-4)
EXP3_TRAJECTORIES: int = 1000  # simulated series per setting; Figures 2-4
EXP3_CASE_A_L: int = 1  # Figure 2
EXP3_CASE_A_N: int = 100  # returns; Figure 2
EXP3_CASE_B_L: int = 2  # Figure 3
EXP3_CASE_B_N: int = 4000  # returns; Figure 3
EXP3_CDF_POINTS_A: tuple[float, ...] = (0.01, 0.02, 0.03, 0.04, 0.05)  # bits; Figure 2
EXP3_PAPER_CDF_A: tuple[float, ...] = (0.48, 0.74, 0.88, 0.94, 0.98)  # read from Figure 2
EXP3_CDF_POINTS_B: tuple[float, ...] = (0.0005, 0.001, 0.0015, 0.002)  # bits; Figure 3
EXP3_PAPER_CDF_B: tuple[float, ...] = (0.40, 0.78, 0.92, 0.98)  # read from Figure 3
EXP3_KS_L: int = 1  # Figure 4
EXP3_KS_N_VALUES: tuple[int, ...] = (10, 20, 40, 50, 60, 80, 100, 150, 200, 300, 400, 600, 800, 1000)  # returns; Figure 4 (grid not specified in the text)
EXP3_PAPER_KS_SMALL_N: tuple[tuple[int, float], ...] = ((10, 0.099), (20, 0.085))  # read from Figure 4
EXP3_PAPER_KS_LARGE_N: int = 150  # from this n on, Figure 4 shows a flat statistic
EXP3_PAPER_KS_LARGE_RANGE: tuple[float, float] = (0.025, 0.036)  # read from Figure 4
EXP3_PAPER_VALID_N: int = 100  # sample size from which the gamma law holds; Section 3.2.2
EXP3_KS_REPLICATIONS: int = 200  # independent repetitions of the Figure 4 study; not specified in the paper

# Experiment 4: statistical test (Section 3.3, Figure 5)
EXP4_L: int = 1  # Figure 5
EXP4_N_VALUES: tuple[int, ...] = (200, 400, 600, 800, 1000)  # returns; Figure 5
EXP4_CURVE_N_MIN: int = 100  # smallest n of the plotted curves; not specified in the paper
EXP4_CURVE_N_MAX: int = 1000  # largest n of the plotted curves; Figure 5
# Figure 5 thresholds at EXP4_N_VALUES, read from the plot, one tuple per p-value in ALPHAS
EXP4_PAPER_THRESHOLDS: tuple[tuple[float, ...], ...] = (
    (0.020, 0.010, 0.007, 0.005, 0.006),
    (0.034, 0.016, 0.011, 0.009, 0.008),
    (0.052, 0.025, 0.016, 0.012, 0.010),
)
EXP4_PAPER_PRECISION: float = 0.001  # one unit of the last digit of a plot reading
EXP4_SIZE_N_VALUES: tuple[int, ...] = (50, 100, 200, 500, 1000)  # returns; not specified in the paper
EXP4_SIZE_REPLICATIONS: int = 100_000  # iid series per n; not specified in the paper
EXP4_POWER_N: int = 100  # returns; window length of Section 4
EXP4_POWER_PI: tuple[float, ...] = (0.3, 0.4, 0.5, 0.55, 0.6, 0.65, 0.7, 0.8)  # P(X_{t+1}=1|X_t=1); not specified in the paper
EXP4_POWER_REPLICATIONS: int = 20_000  # Markov series per pi; not specified in the paper
EXP4_CHUNK: int = 10_000  # series held in memory at once; numerical setting, not specified in the paper

# Experiment 5: empirical study (Section 4, Figure 6)
EXP5_L: int = 1  # Section 4
EXP5_WINDOW: int = 100  # daily returns in the rolling window; Section 4
EXP5_START: str = "2021-01-01"  # first day of the data year; Section 4
EXP5_END: str = "2021-12-31"  # last day of the data year; Section 4
# (label, symbol, source) with source "dataloader" or "yahoo"; assets of Section 4
EXP5_ASSETS: tuple[tuple[str, str, str], ...] = (
    ("CAC 40", "^FCHI", "yahoo"),
    ("Russell 2000", "^RUT", "yahoo"),
    ("Perficient", "PRFT", "dataloader"),
    ("BTC/USD", "X:BTCUSD", "dataloader"),
)
EXP5_PROXY_ASSET: tuple[str, str, str] = ("IWM (Russell 2000 ETF)", "IWM", "dataloader")  # supplementary check; not in the paper
EXP5_CUTOFF_ASSET: str = "BTC/USD"  # asset without an exchange close, for the close-time sensitivity check
EXP5_CUTOFF_HOURS: tuple[int, ...] = tuple(range(1, 25))  # UTC hour ending the day; not specified in the paper
EXP5_CUTOFF_CHUNK_MONTHS: int = 2  # months of hourly bars per request; numerical setting, not specified in the paper
EXP5_WINDOW_PAIRS: int = 101  # alternative window of 101 returns (100 prefix-suffix pairs); sensitivity check
# Share of dates (%) rejecting the EMH at ALPHAS; None where Section 4 gives no number
EXP5_PAPER_REJECTION: tuple[tuple[str, tuple[float | None, ...]], ...] = (
    ("CAC 40", (60.8, 31.0, 4.4)),
    ("Russell 2000", (0.0, 0.0, 0.0)),
    ("Perficient", (57.0, 15.2, None)),
    ("BTC/USD", (4.2, None, None)),
)
EXP5_PAPER_PCT_PRECISION: float = 0.05  # half a unit of the printed percentage
EXP5_PAPER_BTC_FIRST_DATE: str = "2021-04-11"  # Section 4
EXP5_PAPER_EQUITY_FIRST_MONTH: str = "2021-05"  # "end May 2021"; Section 4
EXP5_JUNE: tuple[str, str] = ("2021-06-01", "2021-06-30")  # CAC 40 above Perficient; Section 4
EXP5_LATE_OCTOBER: tuple[str, str] = ("2021-10-16", "2021-10-31")  # Perficient above CAC 40; Section 4
# (date, I_hat^2) points of each panel, read from Figure 6
EXP5_PAPER_FIGURE6: tuple[tuple[str, tuple[tuple[str, float], ...]], ...] = (
    ("CAC 40", (("2021-05-26", 0.055), ("2021-06-26", 0.068), ("2021-07-26", 0.065),
                ("2021-09-25", 0.039), ("2021-11-25", 0.018))),
    ("Russell 2000", (("2021-05-27", 0.012), ("2021-06-27", 0.018), ("2021-07-27", 0.004),
                      ("2021-09-26", 0.002), ("2021-11-26", 0.008))),
    ("Perficient", (("2021-05-27", 0.074), ("2021-06-27", 0.040), ("2021-07-27", 0.054),
                    ("2021-09-25", 0.052), ("2021-09-26", 0.058), ("2021-11-26", 0.022))),
    ("BTC/USD", (("2021-04-11", 0.014), ("2021-05-11", 0.022), ("2021-06-11", 0.030), ("2021-07-11", 0.048),
                 ("2021-08-11", 0.010), ("2021-10-11", 0.012), ("2021-11-11", 0.012), ("2021-12-11", 0.011))),
)
EXP5_PAPER_FIGURE_PRECISION: float = 0.001  # one unit of the last digit of a plot reading (bits)
