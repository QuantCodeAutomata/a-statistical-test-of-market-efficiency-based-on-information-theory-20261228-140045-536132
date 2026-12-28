# A statistical test of market efficiency based on information theory

Replication of Xavier Brouty and Matthieu Garcin, *A statistical test of market efficiency based on information
theory*, 2022, [arXiv:2208.11976](https://arxiv.org/abs/2208.11976).

The paper turns a price series into the binary series `X_i = 1{P_i − P_{i−1} > 0}`, defines the *market
information* `I^(L+1)` as the gap between the entropy expected under the efficient market hypothesis and the
entropy of the observed sequences of length L + 1, and shows that its estimator follows asymptotically a
Gamma(2^(L−1), 1/(n ln 2)) law under that hypothesis, which yields a statistical test.

Findings, comparison with the paper, deviations and open differences are in
[`results/RESULTS.md`](results/RESULTS.md).

## Experiments

| Module | What it does | Paper |
|---|---|---|
| `exp.exp1` | Estimator, Theorem 1, exact first moment under the event E, bias under the EMH | Sections 2 and 3.1 |
| `exp.exp2` | Error bound of the summand approximation | Theorem 2, equation (10), Figure 1 |
| `exp.exp3` | Simulated against asymptotic gamma distribution, Kolmogorov-Smirnov study | Section 3.2.2, Figures 2-4 |
| `exp.exp4` | p-values, critical information, size and power of the test | Section 3.3, Figure 5 |
| `exp.exp5` | Rolling market information and test on CAC 40, Russell 2000, Perficient and BTC/USD in 2021 | Section 4, Figure 6 |

## Setup

Python 3.12.

```bash
pip install -r requirements.txt
```

`exp.exp5` and the market-data tests need two API keys, read from the environment or from an uncommitted `.env`
file (see `.env.example`):

- `DATALOADER_API_KEY`: QuantX Dataloader, <https://quantx.limex.pro/>
- `MASSIVE_API_KEY`: Massive, <https://massive.com/>

The CAC 40 and Russell 2000 index levels come from Yahoo Finance and need no key.

## Run

All commands run from the repository root. Each experiment runs the paper's configuration.

```bash
python -m exp.exp1
python -m exp.exp2
python -m exp.exp3
python -m exp.exp4
python -m exp.exp5
```

Tables (`.csv`), metrics (`.json`) and figures (`.png`) are written to `results/`. `./reproduce.sh` installs the
requirements, runs the tests and then all five experiments.

## Tests

```bash
python -m pytest                        # all tests
python -m pytest -m "not market_data"   # without downloaded market data
```

## Layout

```
src/       estimator, moments, error bound, test, rolling window, reporting; all parameters in src/config.py
exp/       one script per experiment
data/      data_loader.py (market data) and generate_synthetic.py (simulated binary series)
tests/     unit tests of src/ and tests of the experiments
results/   result tables, figures and RESULTS.md
```
