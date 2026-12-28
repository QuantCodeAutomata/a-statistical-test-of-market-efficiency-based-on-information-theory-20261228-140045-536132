# Guide for coding agents and contributors

Replication of Brouty and Garcin, *A statistical test of market efficiency based on information theory*
(arXiv:2208.11976): the market information estimator, its moments and asymptotic gamma law, the resulting test of
market efficiency and its application to four assets in 2021 (Figures 1-6).

## Layout

- `src/config.py`: every parameter, as module-level upper-case variables grouped by experiment.
- `src/symbolic.py`, `src/information.py`: binary series, Gray-code prefixes, entropies and the estimator.
- `src/moments.py`: exact first moment (Proposition 2) and asymptotic mean.
- `src/error_bound.py`: Theorem 2 and equation (10).
- `src/market_test.py`: gamma null law, p-values, critical values and Kolmogorov-Smirnov checks.
- `src/rolling.py`: rolling-window information and daily closes at a chosen hour.
- `src/reporting.py`: verdicts against the paper and writing of result files.
- `data/data_loader.py` (market data), `data/generate_synthetic.py` (simulated series).
- `exp/exp1.py` to `exp/exp5.py`: experiments; `tests/`: pytest; `results/`: outputs and `RESULTS.md`.

## Commands

```bash
pip install -r requirements.txt
python -m pytest
python -m pytest -m "not market_data"
python -m exp.exp1     # likewise exp2, exp3, exp4, exp5; these are the full paper configuration
./reproduce.sh         # requirements, tests and all experiments
```

## Conventions

- Parameters only in `src/config.py`, each with its meaning, unit and source.
- Data only through `data/`; no loaders or generators elsewhere.
- All entropies use base 2 and the convention 0 log 0 = 0; the gamma law uses shape and scale.
- A window of n returns gives n − L prefix-suffix pairs; the gamma law uses n.
- Unit tests use small or synthetic inputs. Tests on market data are marked `market_data`, load a reduced slice
  once per session through `data/data_loader.py`, and are skipped without API keys.
- API keys live only in the environment or an uncommitted `.env`; `.env.example` holds empty entries.
- Never commit downloaded data or series derived from it; `results/` holds aggregate tables and static images.
- Rerunning an experiment overwrites its files in `results/`. The numbers and verdicts in `results/RESULTS.md`
  must then be checked against the new files and updated by hand.
- Numbers attributed to the paper's figures are readings of the plotted curves, stored in `src/config.py`.
