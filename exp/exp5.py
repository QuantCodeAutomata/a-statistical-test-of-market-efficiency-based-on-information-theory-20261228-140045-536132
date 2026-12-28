"""Rolling-window market information and EMH test on four assets in 2021 (Section 4, Figure 6)."""

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

from data.data_loader import fetch_hourly_closes, load_close
from src import config
from src.market_test import critical_information, rejection_rate
from src.reporting import claim_verdict, save_figure, save_metrics, save_table, verdict
from src.rolling import daily_closes_at, rolling_information


def load_information() -> tuple[dict[str, pd.Series], dict[str, dict]]:
    """Information series and data metadata of the four assets and of the ETF check."""
    information, metadata = {}, {}
    for label, symbol, source in (*config.EXP5_ASSETS, config.EXP5_PROXY_ASSET):
        closes, meta = load_close(symbol, source, config.EXP5_START, config.EXP5_END)
        information[label] = rolling_information(closes, config.EXP5_WINDOW, config.EXP5_L)
        meta["estimation_dates"] = len(information[label])
        meta["first_estimation_date"] = information[label].index[0].strftime("%Y-%m-%d")
        meta["last_estimation_date"] = information[label].index[-1].strftime("%Y-%m-%d")
        metadata[label] = meta
        print(label, meta)
    return information, metadata


def rejection_table(information: dict[str, pd.Series]) -> pd.DataFrame:
    """Share of dates (%) at which the EMH is rejected, per asset and level."""
    paper = dict(config.EXP5_PAPER_REJECTION)
    rows = []
    for label, series in information.items():
        for k, alpha in enumerate(config.ALPHAS):
            share = 100 * rejection_rate(series.to_numpy(), config.EXP5_L, config.EXP5_WINDOW, alpha)
            reported = paper.get(label, (None,) * len(config.ALPHAS))[k]
            rows.append({
                "asset": label,
                "confidence": 1 - alpha,
                "dates": len(series),
                "rejected_dates": int(round(share * len(series) / 100)),
                "rejected_pct": share,
                "paper_pct": reported,
                "verdict": "" if reported is None else verdict(share, reported, config.EXP5_PAPER_PCT_PRECISION),
            })
    return pd.DataFrame(rows)


def rejection_shares(closes: pd.Series, window: int) -> dict:
    """First estimation date and rejected share (%) per level for one price series.

    The test keeps n = EXP5_WINDOW in the null law whatever the window.
    """
    series = rolling_information(closes, window, config.EXP5_L)
    shares = {
        f"rejected_pct_at_{100 * (1 - alpha):.1f}": 100 * rejection_rate(
            series.to_numpy(), config.EXP5_L, config.EXP5_WINDOW, alpha)
        for alpha in config.ALPHAS
    }
    return {"first_estimation_date": series.index[0].strftime("%Y-%m-%d"), **shares}


def window_sensitivity() -> pd.DataFrame:
    """Rejected shares with 100 and with 101 returns in the window."""
    rows = []
    for label, symbol, source in config.EXP5_ASSETS:
        closes, _ = load_close(symbol, source, config.EXP5_START, config.EXP5_END)
        for window in (config.EXP5_WINDOW, config.EXP5_WINDOW_PAIRS):
            rows.append({"asset": label, "window_returns": window, **rejection_shares(closes, window)})
    return pd.DataFrame(rows)


def cutoff_sensitivity() -> pd.DataFrame:
    """Rejected shares of the round-the-clock asset for every daily cut-off hour."""
    symbol, source = next((s, src) for label, s, src in config.EXP5_ASSETS if label == config.EXP5_CUTOFF_ASSET)
    hourly = fetch_hourly_closes(symbol, config.EXP5_START, config.EXP5_END, config.EXP5_CUTOFF_CHUNK_MONTHS)
    table = pd.DataFrame([
        {"cutoff_hour_utc": hour, **rejection_shares(daily_closes_at(hourly, hour), config.EXP5_WINDOW)}
        for hour in config.EXP5_CUTOFF_HOURS
    ])
    # The midnight cut-off must rebuild the daily bars of the same source.
    daily, _ = load_close(symbol, source, config.EXP5_START, config.EXP5_END)
    assert rejection_shares(daily, config.EXP5_WINDOW) == table.iloc[-1].drop("cutoff_hour_utc").to_dict()
    return table


def summary_table(information: dict[str, pd.Series]) -> pd.DataFrame:
    """Mean information per asset over all dates and over the two periods of Section 4."""
    equity_start = information["CAC 40"].index[0]
    rows = []
    for label, series in information.items():
        rows.append({
            "asset": label,
            "mean_information": series.mean(),
            "mean_from_equity_start": series[equity_start:].mean(),
            "max_information": series.max(),
            "mean_june": series[slice(*config.EXP5_JUNE)].mean(),
            "mean_late_october": series[slice(*config.EXP5_LATE_OCTOBER)].mean(),
        })
    return pd.DataFrame(rows)


def figure_readings(information: dict[str, pd.Series]) -> pd.DataFrame:
    """I_hat^2 on the dates read from Figure 6 (last estimate on or before each date)."""
    rows = []
    for label, points in config.EXP5_PAPER_FIGURE6:
        series = information[label]
        for date, paper in points:
            value = series.asof(pd.Timestamp(date))
            rows.append({
                "asset": label, "figure_date": date, "information": value, "paper_figure6": paper,
                "verdict": verdict(value, paper, config.EXP5_PAPER_FIGURE_PRECISION),
            })
    return pd.DataFrame(rows)


def comparison_table(information: dict[str, pd.Series], rejections: pd.DataFrame,
                     summary: pd.DataFrame) -> pd.DataFrame:
    """Every number and qualitative statement of Section 4 next to the replication."""
    rows = [
        {"quantity": f"{r.asset}: dates rejecting the EMH at {100 * r.confidence:.1f}% (%)",
         "paper": f"{r.paper_pct:.1f}", "replication": f"{r.rejected_pct:.1f}", "verdict": r.verdict}
        for r in rejections.dropna(subset=["paper_pct"]).itertuples()
    ]
    mean = summary.set_index("asset")
    low = max(mean.mean_from_equity_start[["Russell 2000", "BTC/USD"]])
    high = min(mean.mean_from_equity_start[["CAC 40", "Perficient"]])
    cac, prft = mean.loc["CAC 40"], mean.loc["Perficient"]
    btc_start = information["BTC/USD"].index[0].strftime("%Y-%m-%d")
    equity_month = information["CAC 40"].index[0].strftime("%Y-%m")
    rows += [
        {"quantity": "Lower information for Russell 2000 and BTC/USD than for CAC 40 and Perficient",
         "paper": "yes", "replication": f"largest low-group mean {low:.4f}, smallest high-group mean {high:.4f}",
         "verdict": claim_verdict(low < high)},
        {"quantity": "June: CAC 40 information above Perficient", "paper": "yes",
         "replication": f"{cac.mean_june:.4f} vs {prft.mean_june:.4f}",
         "verdict": claim_verdict(cac.mean_june > prft.mean_june)},
        {"quantity": "Late October: Perficient information above CAC 40", "paper": "yes",
         "replication": f"{prft.mean_late_october:.4f} vs {cac.mean_late_october:.4f}",
         "verdict": claim_verdict(prft.mean_late_october > cac.mean_late_october)},
        {"quantity": "First BTC/USD estimation date", "paper": config.EXP5_PAPER_BTC_FIRST_DATE,
         "replication": btc_start, "verdict": claim_verdict(btc_start == config.EXP5_PAPER_BTC_FIRST_DATE)},
        {"quantity": "First month of the CAC 40 series", "paper": config.EXP5_PAPER_EQUITY_FIRST_MONTH,
         "replication": equity_month, "verdict": claim_verdict(equity_month == config.EXP5_PAPER_EQUITY_FIRST_MONTH)},
    ]
    return pd.DataFrame(rows)


def plot_information(information: dict[str, pd.Series]) -> None:
    """Figure 6: information of the four assets with the three test thresholds."""
    figure, axes = plt.subplots(2, 2, figsize=(13, 8), sharey=True)
    for axis, (label, _, _) in zip(axes.flat, config.EXP5_ASSETS):
        series = information[label]
        axis.plot(series.index, series, color="tab:blue", label=r"$\hat I^2$")
        for alpha, style in zip(config.ALPHAS, (":", "--", "-")):
            level = critical_information(alpha, config.EXP5_L, config.EXP5_WINDOW)
            axis.axhline(level, color="grey", ls=style, label=f"{1 - alpha:.1%} confidence")
        for name, points in config.EXP5_PAPER_FIGURE6:
            if name == label:
                dates = pd.to_datetime([date for date, _ in points])
                axis.plot(dates, [value for _, value in points], "rx", label="read from the paper")
        axis.set_title(label)
        axis.set_xlabel("date (2021)")
        axis.set_ylabel(r"$\hat I^2$ (bits)")
        axis.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
        axis.grid(True, alpha=0.3)
    axes.flat[0].legend(fontsize=8)
    figure.suptitle(f"Figure 6: market information, window of {config.EXP5_WINDOW} daily returns")
    figure.tight_layout()
    save_figure(figure, "exp5_figure6_information")


def main() -> None:
    """Run the empirical study and write the aggregate tables and the figure."""
    information, metadata = load_information()
    rejections = rejection_table(information)
    summary = summary_table(information)
    readings = figure_readings(information)
    comparison = comparison_table(information, rejections, summary)

    cutoffs = cutoff_sensitivity()
    share = cutoffs["rejected_pct_at_95.0"]
    save_table(window_sensitivity(), "exp5_window_sensitivity")
    save_table(cutoffs, "exp5_cutoff_sensitivity")
    save_table(rejections, "exp5_rejections")
    save_table(summary, "exp5_information_summary")
    save_table(readings, "exp5_figure6_readings")
    save_table(comparison, "exp5_comparison")
    save_metrics({
        "window_returns": config.EXP5_WINDOW,
        "L": config.EXP5_L,
        "critical_information": {
            str(alpha): critical_information(alpha, config.EXP5_L, config.EXP5_WINDOW) for alpha in config.ALPHAS},
        "data": metadata,
        "cutoff_hour_rejected_pct_at_95": {
            "asset": config.EXP5_CUTOFF_ASSET, "min": share.min(), "median": share.median(), "max": share.max()},
        "figure6_reading_verdicts": readings.verdict.value_counts().to_dict(),
    }, "exp5_metrics")
    plot_information(information)
    print(rejections.to_string(index=False))
    print(summary.to_string(index=False))
    print(readings.to_string(index=False))
    print(comparison.to_string(index=False))


if __name__ == "__main__":
    main()
