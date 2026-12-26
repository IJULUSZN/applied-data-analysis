"""Run the stock bond correlation experiment."""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf


def display(value):
    """Print tabular results in a terminal."""
    print(value)


if __name__ == "__main__":

    # Load and normalize the ETF series

    tickers = ["SPY", "TLT"]
    start_date = "2021-12-31"
    end_date = "2026-08-11"
    raw_prices = yf.download(
        tickers, start=start_date, end=end_date, auto_adjust=False, progress=False
    )
    prices = raw_prices["Adj Close"].dropna()
    print("First five observations:")
    display(prices.head())
    print("\nLast five observations:")
    display(prices.tail())
    print(f"\nFirst trading date: {prices.index.min().date()}")
    print(f"Last trading date: {prices.index.max().date()}")
    print(f"Number of trading dates: {len(prices)}")

    normalized_prices = prices / prices.iloc[0] * 100
    print("Normalized prices:")
    display(normalized_prices.head())

    plt.figure(figsize=(12, 6))
    plt.plot(
        normalized_prices.index,
        normalized_prices["SPY"],
        label="SPY - Equities",
        color="purple",
    )
    plt.plot(
        normalized_prices.index,
        normalized_prices["TLT"],
        label="TLT - Long-term bonds",
        color="yellow",
    )
    plt.axhline(100, color="gray", linestyle="--", label="Starting value")
    plt.xlabel("Date")
    plt.ylabel("Normalized value ($)")
    plt.title("Normalized SPY and TLT Price Series - Starting at $100")
    plt.legend()
    plt.grid(alpha=0.4)
    plt.tight_layout()
    plt.show()
    plt.show()

    window_start = "2021-12-31"
    window_end = "2022-06-30"
    six_month_prices = prices.loc[window_start:window_end]
    actual_start_date = six_month_prices.index[0]
    actual_end_date = six_month_prices.index[-1]
    starting_prices = six_month_prices.iloc[0]
    ending_prices = six_month_prices.iloc[-1]
    percent_changes = (ending_prices / starting_prices - 1) * 100
    print(f"Start date: {actual_start_date.date()}")
    print(f"End date: {actual_end_date.date()}")
    for ticker in ["SPY", "TLT"]:
        print(
            f"{ticker}: ${starting_prices[ticker]:.2f} to ${ending_prices[ticker]:.2f} ({percent_changes[ticker]:.2f}%)"
        )

    if percent_changes["SPY"] < 0 and percent_changes["TLT"] < 0:
        print("Both SPY and TLT declined during this window.")
    else:
        print("Both assets did not decline during this window.")

    # Measure rolling dependence and return variability

    daily_returns = prices.pct_change().dropna()
    print("First five daily returns:")
    display(daily_returns.head())

    rolling_correl = daily_returns["SPY"].rolling(window=60).corr(daily_returns["TLT"])
    print("First available rolling correlations:")
    display(rolling_correl.dropna().head())

    valid_correl = rolling_correl.dropna()
    average_correl = valid_correl.mean()
    min_correl = valid_correl.min()
    max_correl = valid_correl.max()
    positive_days = (valid_correl > 0).sum()
    negative_days = (valid_correl < 0).sum()
    total_days = len(valid_correl)
    positive_percent = positive_days / total_days * 100
    negative_percent = negative_days / total_days * 100
    print("60-Day Rolling Correlation Summary")
    print("----------------------------------")
    print(f"Average correlation: {average_correl:.3f}")
    print(f"Minimum correlation: {min_correl:.3f}")
    print(f"Maximum correlation: {max_correl:.3f}")
    print(f"Positive-correlation dates: {positive_days}")
    print(f"Negative-correlation dates: {negative_days}")
    print(f"Percentage positive: {positive_percent:.2f}%")
    print(f"Percentage negative: {negative_percent:.2f}%")
    if average_correl > 0:
        print("Overall average relationship: Positive")
    elif average_correl < 0:
        print("Overall average relationship: Negative")
    else:
        print("Overall average relationship: No correlation")

    positive_correl = rolling_correl[rolling_correl > 0].dropna()
    positive_dates = positive_correl.groupby(positive_correl.index.year).idxmax()
    print("Examples of positive correlation:")
    for year, date in positive_dates.items():
        value = rolling_correl.loc[date]
        print(f"{date.date()}: correlation = {value:.3f}")

    plt.figure(figsize=(13, 6))
    plt.axhspan(0, 1, color="green", alpha=0.12, label="Positive correlation")
    plt.axhspan(-1, 0, color="red", alpha=0.12, label="Negative correlation")
    plt.plot(
        rolling_correl.index,
        rolling_correl,
        color="purple",
        linewidth=1.5,
        label="60-day rolling correlation",
    )
    plt.axhline(
        y=0, color="black", linestyle="--", linewidth=1, label="Zero correlation"
    )
    for date in positive_dates:
        value = rolling_correl.loc[date]
        plt.scatter(date, value, color="darkgreen", edgecolor="black", s=60, zorder=3)
    plt.title("60-Day Rolling Correlation Between SPY and TLT Daily Returns")
    plt.xlabel("Date")
    plt.ylabel("Correlation")
    plt.ylim(-1, 1)
    plt.legend(loc="best")
    plt.grid(alpha=0.4)
    plt.tight_layout()
    plt.show()

    return_summ = daily_returns.agg(["mean", "min", "max", "std"]).T
    return_summ = return_summ * 100
    return_summ.columns = [
        "Mean Return (%)",
        "Min Return (%)",
        "Max Return (%)",
        "Standard Deviation (%)",
    ]
    print("Daily Returns summary")
    display(return_summ.round(3))

    spy_UP = return_summ.loc["SPY", "Standard Deviation (%)"]
    tlt_UP = return_summ.loc["TLT", "Standard Deviation (%)"]
    if spy_UP > tlt_UP:
        print("SPY had > daily umpredictability than TLT.")
    elif tlt_UP > spy_UP:
        print("TLT had > daily unpredictability than SPY.")
    else:
        print("SPY and TLT = daily unpredictability.")
