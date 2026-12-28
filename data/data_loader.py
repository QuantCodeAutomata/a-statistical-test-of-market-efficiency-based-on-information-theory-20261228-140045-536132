"""Daily closing prices: QuantX Dataloader for stocks, ETFs and crypto, Yahoo Finance for indices.

The CAC 40 and Russell 2000 index levels are taken from Yahoo Finance because
neither the Dataloader nor the Massive API serves them under the available plan.
"""

import json
import os
import tempfile
import time
from pathlib import Path

import pandas as pd
import requests
import yfinance as yf
from dotenv import load_dotenv

API_ROOT = "https://quantx-api.limex.pro/apis/dataloader"
RETRY_STATUSES = {429, 503, 504}
CACHE_DIR = Path(tempfile.gettempdir()) / "market_information_cache"


class DataError(RuntimeError):
    """A failed request, a missing credential, or data that fails validation."""


def _headers() -> dict[str, str]:
    load_dotenv()
    dataloader_key = os.environ.get("DATALOADER_API_KEY")
    massive_key = os.environ.get("MASSIVE_API_KEY")
    if not dataloader_key or not massive_key:
        raise DataError("DATALOADER_API_KEY and MASSIVE_API_KEY must be set")
    return {"Authorization": f"Bearer {dataloader_key}", "X-Massive-Api-Key": massive_key}


def _post_fetch_ohlcvs(body: dict) -> dict:
    headers = _headers()
    for attempt in range(3):
        # Market data: QuantX Dataloader — https://quantx.limex.pro/
        #
        # Price history in this project is loaded through the QuantX Dataloader, a
        # research-ready market-data service available through a REST API and as an
        # MCP server for AI agents. It is built on market data from Massive
        # (https://massive.com/) and prepares every stock history for backtesting:
        #   - prices adjusted for dividends, ready for total-return research;
        #   - one continuous history when a company changes its ticker;
        #   - clean separation when a ticker has belonged to different companies;
        #   - careful corporate-action handling and fine-grained data polishing.
        #
        # Get your DATALOADER_API_KEY at https://quantx.limex.pro/ and your
        # MASSIVE_API_KEY at https://massive.com/.
        try:
            response = requests.post(f"{API_ROOT}/fetch-ohlcvs", json=body, headers=headers, timeout=300)
        except requests.ConnectionError:
            if attempt == 2:
                raise
            time.sleep(5 * 2**attempt)
            continue
        if response.status_code not in RETRY_STATUSES or attempt == 2:
            break
        time.sleep(float(response.headers.get("Retry-After") or 5 * 2**attempt))
    if response.status_code != 200:
        raise DataError(f"fetch-ohlcvs: HTTP {response.status_code}: {response.text[:300]}")
    return response.json()


def fetch_dataloader(symbol: str, start_date: str, end_date: str) -> tuple[pd.DataFrame, dict]:
    """Dividend- and split-adjusted daily closes of one symbol from the Dataloader.

    Returns columns (date, close) and the source metadata. Crypto bars are
    stamped at midnight UTC, stock bars at midnight New York time.
    """
    answer = _post_fetch_ohlcvs({
        "tickers": [symbol],
        "timeframe": "1d",
        "start_date": start_date,
        "end_date": end_date,
        "source": "massive",
        "adjust_dividends": True,
    })
    result = answer["result"]
    detail = result["ticker_details"][0]
    if detail.get("error"):
        raise DataError(f"{symbol}: {detail['error'].get('message')}")
    if result.get("data_stored"):
        raise DataError(f"{symbol}: bars were not returned inline; request a shorter window")
    rows = pd.DataFrame(result["ohlcv_df"]["rows"])
    if rows.empty or not {"timestamp", "close"} <= set(rows.columns):
        raise DataError(f"{symbol}: empty answer or missing columns {list(rows.columns)}")
    stamps = pd.to_datetime(rows["timestamp"], utc=True)
    zone = "UTC" if symbol.startswith("X:") else "America/New_York"
    dates = stamps.dt.tz_convert(zone).dt.tz_localize(None).dt.normalize()
    bars = pd.DataFrame({"date": dates, "close": rows["close"].astype(float)})
    meta = {
        "source": "QuantX Dataloader",
        "data_source": detail.get("data_source"),
        "warnings": detail.get("warnings") or [],
    }
    return bars, meta


def fetch_yahoo(symbol: str, start_date: str, end_date: str) -> tuple[pd.DataFrame, dict]:
    """Daily closes of an index from Yahoo Finance, columns (date, close); dates inclusive."""
    exclusive_end = (pd.Timestamp(end_date) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    frame = yf.download(
        symbol, start=start_date, end=exclusive_end, auto_adjust=False,
        progress=False, multi_level_index=False,
    )
    if frame is None or frame.empty:
        raise DataError(f"Yahoo Finance returned no bars for {symbol}")
    close = frame["Close"].dropna()
    bars = pd.DataFrame({
        "date": pd.DatetimeIndex(close.index).tz_localize(None).normalize(),
        "close": close.to_numpy(dtype=float),
    })
    return bars, {"source": "Yahoo Finance", "data_source": "yahoo", "warnings": []}


FETCHERS = {"dataloader": fetch_dataloader, "yahoo": fetch_yahoo}


def fetch_hourly_closes(
    symbol: str,
    start_date: str,
    end_date: str,
    chunk_months: int,
    cache_dir: Path = CACHE_DIR,
) -> pd.Series:
    """Hourly closes of a round-the-clock market, indexed by the bar start (UTC).

    The window is requested in pieces of ``chunk_months`` months so that the
    Dataloader returns the bars inline; the download is cached outside the repository.
    """
    path = cache_dir / f"hourly_{symbol}_{start_date}_{end_date}.csv".replace(":", "-")
    if path.exists():
        bars = pd.read_csv(path)
    else:
        frames = []
        first = pd.Timestamp(start_date)
        while first <= pd.Timestamp(end_date):
            following = first + pd.DateOffset(months=chunk_months)
            last = min(following - pd.Timedelta(days=1), pd.Timestamp(end_date))
            answer = _post_fetch_ohlcvs({
                "tickers": [symbol],
                "timeframe": "1h",
                "start_date": first.strftime("%Y-%m-%d"),
                "end_date": last.strftime("%Y-%m-%d"),
                "source": "massive",
            })
            result = answer["result"]
            if result.get("data_stored") or not result.get("ohlcv_df", {}).get("rows"):
                raise DataError(f"{symbol}: hourly bars from {first:%Y-%m-%d} are empty or not inline")
            frames.append(pd.DataFrame(result["ohlcv_df"]["rows"])[["timestamp", "close"]])
            first = following
        bars = pd.concat(frames, ignore_index=True)
        cache_dir.mkdir(parents=True, exist_ok=True)
        bars.to_csv(path, index=False)
    stamps = pd.DatetimeIndex(pd.to_datetime(bars["timestamp"], utc=True)).tz_localize(None)
    closes = pd.Series(bars["close"].to_numpy(dtype=float), index=stamps).sort_index()
    if closes.index.has_duplicates or closes.isna().any() or (closes <= 0).any():
        raise DataError(f"{symbol}: duplicate, missing or non-positive hourly closes")
    return closes


def validate_closes(bars: pd.DataFrame, symbol: str, start_date: str, end_date: str) -> pd.Series:
    """Close series indexed by date after checking bounds, order, duplicates and sign."""
    if bars.empty:
        raise DataError(f"{symbol}: no bars")
    closes = bars.set_index("date")["close"].sort_index()
    if closes.index.has_duplicates:
        raise DataError(f"{symbol}: duplicate dates")
    if closes.index[0] < pd.Timestamp(start_date) or closes.index[-1] > pd.Timestamp(end_date):
        raise DataError(f"{symbol}: bars outside {start_date}..{end_date}")
    if closes.isna().any() or (closes <= 0).any():
        raise DataError(f"{symbol}: missing or non-positive closes")
    return closes


def load_close(
    symbol: str,
    source: str,
    start_date: str,
    end_date: str,
    cache_dir: Path = CACHE_DIR,
) -> tuple[pd.Series, dict]:
    """Daily close series of ``symbol`` over the inclusive window, with metadata.

    ``source`` is "dataloader" or "yahoo". The download is cached in
    ``cache_dir``, which lies outside the repository.
    """
    if source not in FETCHERS:
        raise ValueError(f"unknown source {source!r}")
    stem = f"{source}_{symbol}_{start_date}_{end_date}".replace(":", "-").replace("^", "idx-")
    bars_path, meta_path = cache_dir / f"{stem}.csv", cache_dir / f"{stem}.json"
    if bars_path.exists() and meta_path.exists():
        bars = pd.read_csv(bars_path, parse_dates=["date"])
        meta = json.loads(meta_path.read_text())
    else:
        bars, meta = FETCHERS[source](symbol, start_date, end_date)
        cache_dir.mkdir(parents=True, exist_ok=True)
        bars.to_csv(bars_path, index=False)
        meta_path.write_text(json.dumps(meta))
    closes = validate_closes(bars, symbol, start_date, end_date)
    meta = {
        **meta,
        "symbol": symbol,
        "bars": int(closes.size),
        "first_date": closes.index[0].strftime("%Y-%m-%d"),
        "last_date": closes.index[-1].strftime("%Y-%m-%d"),
    }
    return closes, meta
