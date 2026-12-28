"""The simulation experiments end to end on reduced configurations, and result aggregation."""

import json

import pandas as pd
import pytest

from exp import exp1, exp2, exp3, exp4, exp5
from src import config


@pytest.fixture
def results_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "RESULTS_DIR", tmp_path)
    return tmp_path


def reduce(monkeypatch: pytest.MonkeyPatch, **values: object) -> None:
    for name, value in values.items():
        monkeypatch.setattr(config, name, value)


def test_experiment_1_confirms_theorem_1_and_proposition_2(results_dir, monkeypatch):
    reduce(monkeypatch, EXP1_MC_REPLICATIONS=4000, EXP1_EXHAUSTIVE_PAIRS=8, EXP1_RANDOM_PATHS=200,
           EXP1_N_VALUES=(50, 200, 1000), EXP1_EXTRA_N_VALUES=(200,))
    exp1.main()
    metrics = json.loads((results_dir / "exp1_metrics.json").read_text())
    assert metrics["equivalence_violations"] == 0
    assert metrics["min_information"] >= 0
    assert metrics["max_abs_z_score"] < 4
    assert metrics["bias_loglog_slope"] == pytest.approx(-1.0, abs=0.05)
    assert (results_dir / "exp1_bias.png").stat().st_size > 0


def test_experiment_2_recovers_the_order_of_the_bound(results_dir, monkeypatch):
    reduce(monkeypatch, EXP2_CURVE_N_MIN=200, EXP2_CURVE_N_MAX=300)
    exp2.main()
    metrics = json.loads((results_dir / "exp2_metrics.json").read_text())
    assert metrics["bound_exponents"]["2"] == pytest.approx(-1.75)
    assert metrics["exact_remainder_below_q2_bound_on_grid"]
    assert len(pd.read_csv(results_dir / "exp2_bounds.csv")) == 20


def test_experiment_3_writes_the_distribution_and_ks_tables(results_dir, monkeypatch):
    reduce(monkeypatch, EXP3_KS_REPLICATIONS=3, EXP3_KS_N_VALUES=(10, 20, 150, 400), EXP3_CASE_B_N=500)
    exp3.main()
    table = pd.read_csv(results_dir / "exp3_ks.csv")
    assert table.n.tolist() == [10, 20, 150, 400]
    assert table.ks_median.iloc[0] > 2 * table.ks_median.iloc[-1]
    summary = pd.read_csv(results_dir / "exp3_distribution_summary.csv")
    assert summary.simulated_mean.iloc[0] == pytest.approx(summary.gamma_mean.iloc[0], rel=0.15)


def test_experiment_4_has_nominal_size_and_increasing_power(results_dir, monkeypatch):
    reduce(monkeypatch, EXP4_SIZE_REPLICATIONS=4000, EXP4_SIZE_N_VALUES=(200,),
           EXP4_POWER_REPLICATIONS=2000, EXP4_POWER_PI=(0.5, 0.6, 0.7), EXP4_CHUNK=1500)
    exp4.main()
    size = pd.read_csv(results_dir / "exp4_size.csv").set_index("nominal_level")
    assert size.rejection_rate[0.05] == pytest.approx(0.05, abs=0.015)
    assert json.loads((results_dir / "exp4_metrics.json").read_text())["power_increases_with_dependence"]
    assert (results_dir / "exp4_figure5_thresholds.png").stat().st_size > 0


def test_figure_6_statistics_compare_mean_and_maximum_per_asset():
    summary = pd.DataFrame([
        {"asset": label, "mean_information": mean, "max_information": 2 * maximum}
        for label, mean, maximum in config.EXP5_PAPER_FIGURE6
    ])
    table = exp5.figure_statistics(summary).set_index("statistic")
    assert (table.loc["mean", "verdict"] == "reproduced").all()
    assert (table.loc["maximum", "verdict"] == "not reproduced").all()
