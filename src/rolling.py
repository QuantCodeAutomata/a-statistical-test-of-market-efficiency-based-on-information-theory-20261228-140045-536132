"""Rolling-window market information of a price series (paper Section 4)."""

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

from src.information import market_information
from src.symbolic import binary_series


def rolling_information(closes: pd.Series, window: int, L: int) -> pd.Series:
    """I_hat^{L+1} at every date from the last ``window`` price returns.

    The value dated t uses the closes P_{t-window}..P_t only. Fewer than
    ``window`` returns raise an error.
    """
    if not closes.index.is_monotonic_increasing or closes.index.has_duplicates:
        raise ValueError("closes must have a strictly increasing index")
    if closes.size <= window:
        raise ValueError(f"need more than {window} closes, got {closes.size}")
    windows = sliding_window_view(binary_series(closes.to_numpy()), window)
    values = np.atleast_1d(market_information(windows, L))
    return pd.Series(values, index=closes.index[window:], name="information")


def daily_closes_at(hourly_closes: pd.Series, cutoff_hour: int) -> pd.Series:
    """Daily closes of a round-the-clock market cut at ``cutoff_hour`` UTC (1..24).

    ``hourly_closes`` is indexed by the start of each hourly bar in UTC; the
    close of day d is that of the bar ending at d + ``cutoff_hour`` hours.
    """
    if not 1 <= cutoff_hour <= 24:
        raise ValueError("cutoff_hour must lie in 1..24")
    bars = hourly_closes[hourly_closes.index.hour == cutoff_hour - 1]
    return pd.Series(bars.to_numpy(), index=bars.index.normalize(), name="close")
