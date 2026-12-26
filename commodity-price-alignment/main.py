"""Run the commodity price alignment experiment."""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf


def display(value):
    """Print tabular results in a terminal."""
    print(value)


if __name__ == "__main__":

    # Load futures closes and align mismatched calendars

    commod = {"Wheat": "ZW=F", "Crude Oil": "CL=F", "Gold": "GC=F"}
    start_date = "2000-08-01"
    end_date = "2026-09-01"

    price_series = []
    for commod, ticker in commod.items():
        commod_data = yf.download(
            ticker, start=start_date, end=end_date, auto_adjust=False, progress=False
        )
        closing_price = commod_data["Close"].squeeze()
        closing_price.name = commod
        price_series.append(closing_price)
    for series in price_series:
        print(f"\n{series.name}")
        display(series.head())

    commod_units = pd.DataFrame(
        {
            "Commodity": ["Wheat", "Crude Oil", "Gold"],
            "Ticker": ["ZW=F", "CL=F", "GC=F"],
            "Quoted unit": [
                "US cents per bushel",
                "US dollars per barrel",
                "US dollars per troy ounce",
            ],
        }
    )
    display(commod_units)

    prices_outer = pd.concat(price_series, axis=1, join="outer").sort_index()
    missing_bfill = prices_outer.isna().sum()
    prices_ffill = prices_outer.ffill()
    prices_ffill = prices_ffill.dropna()
    missing_after_fill = prices_ffill.isna().sum()
    print("Missing values before forward-fill:")
    print(missing_bfill)
    print("\nMissing values after forward-fill:")
    print(missing_after_fill)
    print("\nNumber of synchronized dates:")
    print(len(prices_ffill))
    print("\nSynchronized date range:")
    print(prices_ffill.index.min().date(), "to", prices_ffill.index.max().date())
    display(prices_ffill.head())

    normalized_ffill = prices_ffill / prices_ffill.iloc[0] * 100
    print("First normalized values:")
    display(normalized_ffill.head())
    print("First row:")
    display(normalized_ffill.iloc[0])

    # Compare normalized prices and extreme observations

    extreme_results = []
    for commod in normalized_ffill.columns:
        min_date = normalized_ffill[commod].idxmin()
        min_value = normalized_ffill[commod].min()
        max_date = normalized_ffill[commod].idxmax()
        max_value = normalized_ffill[commod].max()
        extreme_results.append(
            {
                "Commodity": commod,
                "Minimum date": min_date.date(),
                "Minimum value": min_value,
                "Maximum date": max_date.date(),
                "Maximum value": max_value,
            }
        )
    ffill_extremes = pd.DataFrame(extreme_results)
    ffill_extremes[["Minimum value", "Maximum value"]] = ffill_extremes[
        ["Minimum value", "Maximum value"]
    ].round(2)
    display(ffill_extremes)

    commod_colors = {"Wheat": "green", "Crude Oil": "black", "Gold": "goldenrod"}
    plt.figure(figsize=(14, 7))
    for commod in normalized_ffill.columns:
        color = commod_colors[commod]
        plt.plot(
            normalized_ffill.index,
            normalized_ffill[commod],
            color=color,
            linewidth=1.3,
            label=commod,
        )
        min_date = normalized_ffill[commod].idxmin()
        max_date = normalized_ffill[commod].idxmax()
        min_value = normalized_ffill.loc[min_date, commod]
        max_value = normalized_ffill.loc[max_date, commod]
        plt.scatter(
            min_date,
            min_value,
            s=90,
            marker="o",
            facecolors="white",
            edgecolors=color,
            linewidths=2,
            zorder=3,
        )
        plt.scatter(max_date, max_value, s=90, marker="o", color=color, zorder=3)
    plt.scatter(
        [],
        [],
        marker="o",
        s=90,
        facecolors="white",
        edgecolors="grey",
        linewidths=2,
        label="Minimum",
    )
    plt.scatter([], [], marker="o", s=90, color="grey", label="Maximum")
    plt.xlabel("Date")
    plt.ylabel("Normalized price (starting value = 100)")
    plt.title("Normalized Wheat, Crude Oil and Gold Prices")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()

    prices_inner = pd.concat(price_series, axis=1, join="inner").dropna().sort_index()
    print("Number of dates using forward-fill:")
    print(len(prices_ffill))
    print("\nNumber of dates using an inner join:")
    print(len(prices_inner))
    print("\nInner join date range:")
    print(prices_inner.index.min().date(), "to", prices_inner.index.max().date())
    display(prices_inner.head())

    normalized_inner = prices_inner / prices_inner.iloc[0] * 100
    display(normalized_inner.head())

    inner_extreme_results = []
    for commod in normalized_inner.columns:
        min_date = normalized_inner[commod].idxmin()
        min_value = normalized_inner[commod].min()
        max_date = normalized_inner[commod].idxmax()
        max_value = normalized_inner[commod].max()
        inner_extreme_results.append(
            {
                "Commodity": commod,
                "Minimum date": min_date.date(),
                "Minimum value": min_value,
                "Maximum date": max_date.date(),
                "Maximum value": max_value,
            }
        )
    inner_extremes = pd.DataFrame(inner_extreme_results)
    inner_extremes[["Minimum value", "Maximum value"]] = inner_extremes[
        ["Minimum value", "Maximum value"]
    ].round(2)
    display(inner_extremes)

    plt.figure(figsize=(14, 7))
    for commod in normalized_inner.columns:
        color = commod_colors[commod]
        plt.plot(
            normalized_inner.index,
            normalized_inner[commod],
            color=color,
            linewidth=1.3,
            label=commod,
        )
        min_date = normalized_inner[commod].idxmin()
        max_date = normalized_inner[commod].idxmax()
        min_value = normalized_inner.loc[min_date, commod]
        max_value = normalized_inner.loc[max_date, commod]
        plt.scatter(
            min_date,
            min_value,
            marker="o",
            s=90,
            facecolors="white",
            edgecolors=color,
            linewidths=2,
            zorder=3,
        )
        plt.scatter(max_date, max_value, marker="o", s=90, color=color, zorder=3)
    plt.scatter(
        [],
        [],
        marker="o",
        s=90,
        facecolors="white",
        edgecolors="grey",
        linewidths=2,
        label="Minimum",
    )
    plt.scatter([], [], marker="o", s=90, color="grey", label="Maximum")
    plt.xlabel("Date")
    plt.ylabel("Normalized price (starting value = 100)")
    plt.title("Normalized Wheat, Crude Oil and Gold Prices Using an Inner Join")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()

    join_comparison = pd.DataFrame(
        {
            "Method": ["Outer join with forward-fill", "Inner join"],
            "Number of observations": [len(prices_ffill), len(prices_inner)],
            "First date": [
                prices_ffill.index.min().date(),
                prices_inner.index.min().date(),
            ],
            "Last date": [
                prices_ffill.index.max().date(),
                prices_inner.index.max().date(),
            ],
        }
    )
    display(join_comparison)
