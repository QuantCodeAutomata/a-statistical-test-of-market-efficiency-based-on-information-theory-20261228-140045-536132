# Results

Xavier Brouty and Matthieu Garcin, *A statistical test of market efficiency based on information theory*, 2022,
[arXiv:2208.11976](https://arxiv.org/abs/2208.11976).

**Verdicts.** *Reproduced*: within 10% of the paper's value with the same sign (or within the rounding of the
paper's number), and the paper's qualitative statement holds. *Not reproduced*: opposite sign, a difference above
50%, or a qualitative statement that does not hold. *Partially reproduced*: anything in between. Values "read from
a figure" are limited by the resolution of that figure.

All experiments use the paper's configuration; random seed 20220825.

## Implementation of the market information estimator and Monte Carlo validation of its exact moments and Theorem 1 properties

Simulation only (Sections 2 and 3.1, Theorem 1, Proposition 2). 100,000 Monte Carlo draws per case under the
event E; Theorem 1 is checked on all 65,536 series of 16 returns and on 10,000 random Markov chains of 100 returns,
for L = 1, 2, 3.

| Quantity | Paper | Replication | Verdict |
|---|---|---|---|
| Smallest estimate over all series (Theorem 1) | ≥ 0 | 0 | reproduced |
| Series where "estimate = 0" differs from "all conditional frequencies = 1/2" | 0 | 0 | reproduced |
| Largest \|Monte Carlo − exact first moment\| in standard errors (Proposition 2) | sampling error only | 1.79 | reproduced |
| Smallest bias under the EMH (bits) | > 0 | 0.000722 | reproduced |
| Log-log slope of the exact mean on n (L = 1) | −1 asymptotically | −1.005 | reproduced |
| Exact mean / gamma mean at n = 2000 | 1 asymptotically | 1.0005 | reproduced |

For L = 1 the exact mean falls from 0.0295 bits at n = 50 pairs to 0.00072 bits at n = 2000.

Files: `exp1_comparison.csv`, `exp1_moments.csv`, `exp1_theorem1.csv`, `exp1_metrics.json`, `exp1_bias.png`.

## Numerical evaluation of the asymptotic error bound of Theorem 2 for the summand approximation (Figure 1)

Equation (10) with p = 1/2, t = 1, ε = 1. The paper's values are read from Figure 1 (two decimals).

| q | n = 200 | n = 400 | n = 600 | n = 800 | n = 1000 |
|---|---|---|---|---|---|
| 2, replication | 0.0137 | 0.0041 | 0.0020 | 0.0012 | 0.0008 |
| 2, paper | 0.02 | 0.01 | 0.00 | 0.00 | 0.00 |
| 2, verdict | partially reproduced | not reproduced | reproduced | reproduced | reproduced |
| 3, replication | 0.0757 | 0.0212 | 0.0101 | 0.0060 | 0.0040 |
| 3, paper | 0.07 | 0.02 | 0.01 | 0.00 | 0.00 |
| 3, verdict | reproduced | reproduced | reproduced | not reproduced | reproduced |
| 4, replication | 0.2699 | 0.0736 | 0.0344 | 0.0201 | 0.0132 |
| 4, paper | 0.26 | 0.07 | 0.03 | 0.01 | 0.01 |
| 4, verdict | reproduced | reproduced | reproduced | not reproduced | reproduced |
| 5, replication | 0.7306 | 0.1958 | 0.0906 | 0.0525 | 0.0343 |
| 5, paper | 0.72 | 0.19 | 0.09 | 0.05 | 0.03 |
| 5, verdict | reproduced | reproduced | reproduced | reproduced | reproduced |

| Claim of Section 3.2.1 | Paper | Replication | Verdict |
|---|---|---|---|
| q = 2 gives the smallest bound for n in [50, 1000] | yes | yes | reproduced |
| A lower q gives a lower bound for every n | regardless of n | ordering reverses above n ≈ 1.57·10¹¹ | not reproduced |
| Order of the q = 2 bound | n^−1.75 | n^−1.75 | reproduced |
| The bound decays faster than the n^−1 leading term | yes | yes | reproduced |

The exact remainder, computed by summing over the binomial distribution, lies below the q = 2 bound on the whole
grid and decays with a log-log slope of −2.00.

Files: `exp2_bounds.csv`, `exp2_comparison.csv`, `exp2_crossovers.csv`, `exp2_metrics.json`, `exp2_figure1.png`.

## Simulation-based validation of the asymptotic gamma distribution of the market information estimator under the EMH (Figures 2-4)

Independent fair binary returns, 1,000 trajectories per setting, one-sample Kolmogorov-Smirnov (KS) distance to
Gamma(2^(L−1), 1/(n ln 2)). The Figure 4 study is also repeated 200 times to measure its sampling variation.

| Quantity | Paper (read from figure) | Replication | Verdict |
|---|---|---|---|
| Figure 2 (L = 1, n = 100): CDF at 0.01 / 0.02 / 0.03 / 0.04 / 0.05 bits | 0.48 / 0.74 / 0.88 / 0.94 / 0.98 | 0.493 / 0.744 / 0.883 / 0.933 / 0.969 | reproduced |
| Figure 3 (L = 2, n = 4000): CDF at 0.0005 / 0.001 / 0.0015 / 0.002 bits | 0.40 / 0.78 / 0.92 / 0.98 | 0.393 / 0.757 / 0.919 / 0.969 | reproduced |
| Figure 2: simulated law against gamma law | curves superposed | KS 0.0347, p = 0.175 | reproduced |
| Figure 3: simulated law against gamma law | curves superposed | KS 0.0262, p = 0.490 | reproduced |
| Figure 4: KS at n = 10 | 0.099 | 0.2194 | not reproduced |
| Figure 4: KS at n = 20 | 0.085 | 0.1190 | partially reproduced |
| Figure 4: KS for n ≥ 150, one study | 0.025–0.036 | 0.0166–0.0510 (3 of 7 inside) | partially reproduced |
| Figure 4: KS for n ≥ 150, median of 200 studies | 0.025–0.036 | 0.0263–0.0364 (all inside to 3 decimals) | reproduced |
| Smallest n from which the gamma law is accepted at 5% (median study) | about 100 | 100 | reproduced |
| Figure 4: critical line, p = 5% | 0.038 | 0.0428 | partially reproduced |
| Figure 4: critical line, p = 1% | 0.044 | 0.0513 | partially reproduced |
| Figure 4: critical line, p = 0.1% | 0.049 | 0.0615 | partially reproduced |

A single study is noisy near the threshold: the one plotted stays below the 5% line only from n = 300 on, and at
n = 100 the share of studies accepted at 5% is 0.58.

Sampling-free check of the small-sample points: enumerating all 2^n series gives the exact distance between the
distribution of the estimator and the gamma law.

| n | Exact distance | Median KS of 200 studies | Figure 4 |
|---|---|---|---|
| 10 | 0.2025 | 0.2067 | 0.099 |
| 20 | 0.1126 | 0.1150 | 0.085 |

Files: `exp3_cdf.csv`, `exp3_comparison.csv`, `exp3_distribution_summary.csv`, `exp3_exact_distance.csv`,
`exp3_ks.csv`, `exp3_metrics.json`, `exp3_figure2_L1_n100.png`, `exp3_figure3_L2_n4000.png`,
`exp3_figure4_ks.png`.

## Construction of the statistical test of market efficiency and computation of the p-value / critical information thresholds (Figure 5)

Critical information for L = 1 (bits), the gamma quantile of Section 3.3. Paper values are read from Figure 5.

| p-value | n = 200 | n = 400 | n = 600 | n = 800 | n = 1000 |
|---|---|---|---|---|---|
| 5%, replication | 0.0216 | 0.0108 | 0.0072 | 0.0054 | 0.0043 |
| 5%, paper | 0.020 | 0.010 | 0.007 | 0.005 | 0.006 |
| 5%, verdict | reproduced | reproduced | reproduced | reproduced | partially reproduced |
| 1%, replication | 0.0332 | 0.0166 | 0.0111 | 0.0083 | 0.0066 |
| 1%, paper | 0.034 | 0.016 | 0.011 | 0.009 | 0.008 |
| 1%, verdict | reproduced | reproduced | reproduced | reproduced | partially reproduced |
| 0.1%, replication | 0.0498 | 0.0249 | 0.0166 | 0.0125 | 0.0100 |
| 0.1%, paper | 0.052 | 0.025 | 0.016 | 0.012 | 0.010 |
| 0.1%, verdict | reproduced | reproduced | reproduced | reproduced | reproduced |

The thresholds fall like 1/n and a smaller p-value requires more information (both reproduced).

Size and power of the test are not reported in the paper. Size (100,000 efficient series per n):

| n | 50 | 100 | 200 | 500 | 1000 |
|---|---|---|---|---|---|
| Rejection rate at 5% | 0.0597 | 0.0522 | 0.0535 | 0.0506 | 0.0497 |
| Rejection rate at 1% | 0.0117 | 0.0115 | 0.0110 | 0.0101 | 0.0101 |
| Rejection rate at 0.1% | 0.00134 | 0.00136 | 0.00110 | 0.00089 | 0.00101 |

Power at n = 100 and the 5% level against a Markov chain with P(1 | 1) = π and P(1 | 0) = 1 − π (20,000 series
per π):

| π | 0.3 | 0.4 | 0.5 | 0.55 | 0.6 | 0.65 | 0.7 | 0.8 |
|---|---|---|---|---|---|---|---|---|
| Rejection rate | 0.964 | 0.415 | 0.051 | 0.136 | 0.419 | 0.777 | 0.966 | 1.000 |

Files: `exp4_thresholds.csv`, `exp4_comparison.csv`, `exp4_size.csv`, `exp4_power.csv`, `exp4_metrics.json`,
`exp4_figure5_thresholds.png`, `exp4_power.png`.

## Empirical application: rolling-window market information and EMH statistical test on CAC 40, Russell 2000, Perficient stock, and BTC/USD daily data in 2021 (Figure 6)

L = 1, window of 100 daily returns, daily closes of 2021. Critical information at n = 100: 0.0432 / 0.0664 /
0.0997 bits for 95% / 99% / 99.9%.

| Asset | Source | Closes | Estimation dates |
|---|---|---|---|
| CAC 40 (`^FCHI`) | Yahoo Finance | 258 | 158, 2021-05-26 to 2021-12-31 |
| Russell 2000 (`^RUT`) | Yahoo Finance | 252 | 152, 2021-05-27 to 2021-12-31 |
| Perficient (`PRFT`) | QuantX Dataloader | 252 | 152, 2021-05-27 to 2021-12-31 |
| BTC/USD (`X:BTCUSD`) | QuantX Dataloader | 365 | 265, 2021-04-11 to 2021-12-31 |

Share of dates rejecting the EMH (%):

| Asset, confidence | Paper | Replication | Verdict |
|---|---|---|---|
| CAC 40, 95% | 60.8 | 60.1 | reproduced |
| CAC 40, 99% | 31.0 | 32.3 | reproduced |
| CAC 40, 99.9% | 4.4 | 4.4 | reproduced |
| Russell 2000, 95% / 99% / 99.9% | 0 / 0 / 0 | 0 / 0 / 0 | reproduced |
| Perficient, 95% | 57.0 | 55.9 | reproduced |
| Perficient, 99% | 15.2 | 14.5 | reproduced |
| BTC/USD, 95% | 4.2 | 1.9 | not reproduced |

| Statement of Section 4 | Replication | Verdict |
|---|---|---|
| Less information for Russell 2000 and BTC/USD than for CAC 40 and Perficient | largest mean of the first pair 0.0142, smallest of the second 0.0473 (common period) | reproduced |
| June: CAC 40 above Perficient | mean 0.0826 vs 0.0437 | reproduced |
| Late October: Perficient above CAC 40 | mean 0.0661 vs 0.0417 | reproduced |
| First BTC/USD estimate on 11 April 2021 | 2021-04-11 | reproduced |
| Equity series start at the end of May 2021 | 2021-05-26 (CAC 40) | reproduced |

Agreement with values read from the four panels of Figure 6, one verdict per reading:

| Asset | Readings | Reproduced | Partially | Not reproduced | Mean abs. difference (bits) | Max |
|---|---|---|---|---|---|---|
| CAC 40 | 5 | 3 | 2 | 0 | 0.0083 | 0.0248 |
| Russell 2000 | 5 | 0 | 3 | 2 | 0.0047 | 0.0128 |
| Perficient | 6 | 3 | 3 | 0 | 0.0069 | 0.0199 |
| BTC/USD | 8 | 0 | 5 | 3 | 0.0073 | 0.0154 |

Sensitivity checks, not part of the paper:

- **Window of 101 returns (100 prefix–suffix pairs)**: CAC 40 63.7 / 33.1 / 3.2, Perficient 58.9 / 11.3 / 0,
  Russell 2000 0 / 0 / 0, BTC/USD at 95%: 1.5.
- **Time at which the BTC day ends** (24 cut-off hours, from hourly bars): the 95% rejection share ranges from
  0.0% to 37.4% with a median of 1.5%.
- **IWM, the Russell 2000 ETF**: never rejected at any level, like the index.

Files: `exp5_rejections.csv`, `exp5_comparison.csv`, `exp5_information_summary.csv`,
`exp5_figure6_agreement.csv`, `exp5_window_sensitivity.csv`, `exp5_cutoff_sensitivity.csv`, `exp5_metrics.json`,
`exp5_figure6_information.png`.

## Deviations from the paper

**Interpretations of details the paper leaves open**

- The empirical estimator uses the n − L prefix–suffix pairs inside a window of n returns, with
  p̂ = n_i / (n − L); the gamma law uses n, the number of returns.
- Moments under the event E draw the suffix counts from Binomial(n_i, 1/2) with the prefix probabilities known;
  there n counts prefix–suffix pairs.
- The KS test is one-sample against the gamma distribution function, with exact critical values for 1,000 draws.
- The test of Section 3.3 is one-sided (upper tail).
- Figure 5: the three curves are assigned to p = 5%, 1%, 0.1% from bottom to top, as the caption states.
- The size, power and sensitivity studies, the exact-distance check and the Theorem 1 samples are additions.

**Data**

- The paper does not name its data source. The CAC 40 and Russell 2000 indices come from Yahoo Finance
  (index bars were not available from Massive); Perficient and BTC/USD come from the QuantX Dataloader, built on
  Massive data. Perficient bars are split- and dividend-adjusted. A BTC/USD day ends at 00:00 UTC.
- The data are the closes of calendar year 2021 only. This reproduces the starting dates of Section 4: the first
  full window of BTC/USD ends on 11 April and those of the equity series at the end of May.

**Material gaps**

- *Figure 4 at n = 10 and 20.* The simulation agrees with the exact distribution obtained by enumeration, whose
  distance to the gamma law (0.2025 at n = 10) is twice the plotted value. The plotted points therefore come
  from a procedure that differs from a one-sample KS test of this estimator; the paper does not describe it.
  Counting n prefix–suffix pairs (n + L returns) lowers the median KS to 0.143 and 0.092
  (`ks_median_with_n_pairs` in `exp3_ks.csv`) but does not close the gap at n = 10.
- *Figure 4, critical lines.* The exact KS critical values for 1,000 draws lie above the plotted lines. The paper
  does not say how the lines were computed; cause not identified.
- *Figure 4, large n, single study.* Sampling variation: the median over 200 studies lies in the plotted range.
- *Figure 5 at n = 1000.* The 5% value read from the figure (0.006) exceeds the value at n = 800 (0.005),
  which a gamma quantile decreasing in n cannot do; the gap at this point lies in the plotted or read value.
- *Figure 1.* Three readings are classed as not reproduced; the differences are at most 0.011, close to the
  horizontal axis of the figure. No difference in the formula was found; cause not identified.
- *Section 3.2.1, ordering in q.* The exponent −2 + 1/(2q) of equation (10) decreases with q, so the bounds for
  larger q must eventually fall below that for q = 2. The ordering stated in the paper holds in the plotted
  range, not for every n.
- *BTC/USD rejection share and Figure 6 readings.* The share of rejections depends strongly on the time at which
  the day is cut, and the paper names neither its source nor that time. The cause of the 1.9% against 4.2% gap is
  not identified. The same holds for the Figure 6 readings classed as not reproduced.

## Not reproduced

Nothing to report: every figure (1–6), Theorem 1, Proposition 2 and the empirical statistics of Section 4 are
computed. Individual values that differ from the paper are listed above.
