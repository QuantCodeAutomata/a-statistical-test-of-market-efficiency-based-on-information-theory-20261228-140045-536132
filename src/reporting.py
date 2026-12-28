"""Verdicts against the paper and writing of aggregate result files."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src import config


def verdict(value: float, paper: float, precision: float = 0.0) -> str:
    """Grade ``value`` against the paper's number.

    reproduced: within ``precision`` of the paper's number, or within 10% with
    the same sign; not reproduced: opposite sign or more than 50% away;
    partially reproduced: anything in between.
    """
    difference = abs(value - paper)
    if difference <= precision or (value * paper > 0 and difference <= 0.1 * abs(paper)):
        return "reproduced"
    if value * paper < 0 or difference > 0.5 * abs(paper):
        return "not reproduced"
    return "partially reproduced"


def claim_verdict(holds: bool) -> str:
    """Grade a qualitative statement of the paper."""
    return "reproduced" if holds else "not reproduced"


def save_table(table: pd.DataFrame, name: str) -> Path:
    """Write an aggregate table to results/<name>.csv."""
    config.RESULTS_DIR.mkdir(exist_ok=True)
    path = config.RESULTS_DIR / f"{name}.csv"
    table.to_csv(path, index=False, float_format="%.6g")
    return path


def save_metrics(metrics: dict, name: str) -> Path:
    """Write summary metrics to results/<name>.json."""
    config.RESULTS_DIR.mkdir(exist_ok=True)
    path = config.RESULTS_DIR / f"{name}.json"
    path.write_text(json.dumps(metrics, indent=2, default=_to_builtin) + "\n")
    return path


def save_figure(figure: plt.Figure, name: str) -> Path:
    """Write a static figure to results/<name>.png and close it."""
    config.RESULTS_DIR.mkdir(exist_ok=True)
    path = config.RESULTS_DIR / f"{name}.png"
    figure.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(figure)
    return path


def _to_builtin(value: object) -> object:
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(f"not JSON serialisable: {type(value)}")
