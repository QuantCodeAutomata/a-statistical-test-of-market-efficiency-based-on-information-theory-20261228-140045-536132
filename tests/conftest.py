"""Shared fixtures: a reduced market-data slice and the pytest marker."""

import os

import pytest
from dotenv import load_dotenv

from data.data_loader import load_close

SLICE_START = "2021-01-01"
SLICE_END = "2021-06-30"
SLICE_ASSETS = (("Perficient", "PRFT", "dataloader"), ("BTC/USD", "X:BTCUSD", "dataloader"),
                ("CAC 40", "^FCHI", "yahoo"))


def pytest_configure(config: pytest.Config) -> None:
    """Register the marker of the tests that need downloaded market data."""
    config.addinivalue_line("markers", "market_data: test that needs downloaded market data")


@pytest.fixture(scope="session")
def market_slice(request: pytest.FixtureRequest) -> dict:
    """Closes and metadata of three assets of Section 4 over six months, cached between runs."""
    load_dotenv()
    if not os.environ.get("DATALOADER_API_KEY") or not os.environ.get("MASSIVE_API_KEY"):
        pytest.skip("DATALOADER_API_KEY or MASSIVE_API_KEY is not set")
    cache_dir = request.config.cache.mkdir("market_slice")
    return {
        label: load_close(symbol, source, SLICE_START, SLICE_END, cache_dir=cache_dir)
        for label, symbol, source in SLICE_ASSETS
    }
