import pytest

from src.reporting import claim_verdict, verdict


@pytest.mark.parametrize("value, paper, precision, expected", [
    (10.9, 10.0, 0.0, "reproduced"),
    (13.0, 10.0, 0.0, "partially reproduced"),
    (16.0, 10.0, 0.0, "not reproduced"),
    (-10.0, 10.0, 0.0, "not reproduced"),
    (0.0, 0.0, 0.0, "reproduced"),
    (0.001, 0.0, 0.01, "reproduced"),
])
def test_verdict_thresholds(value, paper, precision, expected):
    assert verdict(value, paper, precision) == expected


def test_claim_verdict():
    assert claim_verdict(True) == "reproduced"
    assert claim_verdict(False) == "not reproduced"
