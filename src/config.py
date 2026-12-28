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
EXP1_EXHAUSTIVE_PAIRS: int = 16  # prefix-suffix pairs; all series of L + this many returns check Theorem 1; not specified in the paper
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
# Figure 1 curves digitised at EXP2_N_VALUES, one tuple per q in EXP2_Q_VALUES;
# 0.0 where a curve cannot be told apart from the axis
EXP2_PAPER_BOUNDS: tuple[tuple[float, ...], ...] = (
    (0.012, 0.0035, 0.0, 0.0, 0.0),
    (0.075, 0.020, 0.010, 0.006, 0.005),
    (0.269, 0.072, 0.034, 0.020, 0.013),
    (0.726, 0.195, 0.089, 0.052, 0.034),
)
EXP2_PAPER_PRECISION: float = 0.0025  # one pixel of the Figure 1 ordinate

# Experiment 3: asymptotic gamma distribution (Figures 2-4)
EXP3_TRAJECTORIES: int = 1000  # simulated series per setting; Figures 2-4
EXP3_CASE_A_L: int = 1  # Figure 2
EXP3_CASE_A_N: int = 100  # returns; Figure 2
EXP3_CASE_B_L: int = 2  # Figure 3
EXP3_CASE_B_N: int = 4000  # returns; Figure 3
EXP3_CDF_POINTS_A: tuple[float, ...] = (0.01, 0.02, 0.03, 0.04, 0.05)  # bits; Figure 2
EXP3_PAPER_CDF_A: tuple[float, ...] = (0.497, 0.741, 0.855, 0.927, 0.967)  # simulated curve digitised from Figure 2
EXP3_CDF_POINTS_B: tuple[float, ...] = (0.0005, 0.001, 0.0015, 0.002)  # bits; Figure 3
EXP3_PAPER_CDF_B: tuple[float, ...] = (0.398, 0.751, 0.912, 0.980)  # simulated curve digitised from Figure 3
EXP3_PAPER_CDF_PRECISION: float = 0.004  # one pixel of the Figure 2 and 3 ordinate
EXP3_KS_L: int = 1  # Figure 4
EXP3_KS_N_VALUES: tuple[int, ...] = (10, 20, 40, 50, 60, 80, 100, 150, 200, 300, 400, 600, 800, 1000)  # returns; Figure 4 (grid not specified in the text)
# (n, KS statistic) of every point plotted in Figure 4
EXP3_PAPER_KS: tuple[tuple[int, float], ...] = (
    (20, 0.099), (40, 0.085), (60, 0.070), (80, 0.054), (100, 0.042), (150, 0.035),
    (200, 0.030), (300, 0.026), (400, 0.025), (600, 0.027), (800, 0.027), (1000, 0.025),
)
EXP3_PAPER_KS_PRECISION: float = 0.0005  # half a unit of the last digit of a Figure 4 reading
EXP3_PAPER_KS_LINES: tuple[float, ...] = (0.038, 0.043, 0.049)  # critical lines read from Figure 4, one per p-value in ALPHAS
EXP3_PAPER_VALID_N: int = 100  # sample size from which the gamma law holds; Section 3.2.2
EXP3_EXACT_N: tuple[int, ...] = (10, 20)  # returns; points of Figure 4 checked by enumerating all 2^n series
EXP3_KS_REPLICATIONS: int = 200  # independent repetitions of the Figure 4 study; not specified in the paper

# Experiment 4: statistical test (Section 3.3, Figure 5)
EXP4_L: int = 1  # Figure 5
EXP4_N_VALUES: tuple[int, ...] = (200, 400, 600, 800, 1000)  # returns; Figure 5
EXP4_CURVE_N_MIN: int = 100  # smallest n of the plotted curves; not specified in the paper
EXP4_CURVE_N_MAX: int = 1000  # largest n of the plotted curves; Figure 5
# Figure 5 curves digitised at EXP4_N_VALUES, one tuple per p-value in ALPHAS
EXP4_PAPER_THRESHOLDS: tuple[tuple[float, ...], ...] = (
    (0.0217, 0.0106, 0.0070, 0.0052, 0.0043),
    (0.0331, 0.0165, 0.0109, 0.0082, 0.0065),
    (0.0495, 0.0248, 0.0165, 0.0122, 0.0098),
)
EXP4_PAPER_PRECISION: float = 0.0005  # about one pixel of the Figure 5 ordinate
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
# (asset, time mean, maximum) of I_hat^2 in bits, digitised from the panels of Figure 6
EXP5_PAPER_FIGURE6: tuple[tuple[str, float, float], ...] = (
    ("CAC 40", 0.0536, 0.109),
    ("Russell 2000", 0.0082, 0.023),
    ("Perficient", 0.0480, 0.084),
    ("BTC/USD", 0.0177, 0.056),
)
EXP5_PAPER_FIGURE_PRECISION: float = 0.0005  # about two pixels of the Figure 6 ordinate
