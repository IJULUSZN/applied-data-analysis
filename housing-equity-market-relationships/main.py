"""Run the housing equity market relationships experiment."""

import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import linregress
from matplotlib.ticker import PercentFormatter


def display(value):
    """Print tabular results in a terminal."""
    print(value)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)

    parser.add_argument(
        "--data",
        type=Path,
        default=Path(__file__).resolve().parent / "data" / "Monthly (2).xlsx",
    )

    parser.add_argument(
        "--market",
        type=Path,
        default=Path(__file__).resolve().parent / "data" / "FTSE100 (1).csv",
    )
    args = parser.parse_args()
    input_path = args.data
    if not args.market.is_file():
        parser.error(f"Missing FTSE input: {args.market}")

    if not input_path.is_file():

        parser.error(
            f"Missing housing workbook: {input_path}. See the project README for the expected data."
        )

    # Clean and align house prices and equity closes

    house_file = input_path
    house_raw = pd.read_excel(house_file, sheet_name="Monthly")
    print("House-price dataset loaded successfully.")
    print("Number of rows:", len(house_raw))
    print("\nColumn names:")
    print(house_raw.columns.tolist())
    print("\nFirst five rows:")
    display(house_raw.head())

    house_data = house_raw[[house_raw.columns[0], "Average House Price"]].copy()
    house_data.columns = ["Date", "House Price"]
    house_data["Date"] = pd.to_datetime(house_data["Date"], errors="coerce")
    house_data["House Price"] = pd.to_numeric(
        house_data["House Price"], errors="coerce"
    )
    house_data["Date"] = house_data["Date"].dt.to_period("M").dt.to_timestamp()
    print("Missing values before cleaning:")
    print(house_data.isna().sum())
    house_data = house_data.dropna(subset=["Date", "House Price"])
    house_data = house_data[
        (house_data["Date"] >= "1991-01-01") & (house_data["Date"] <= "2026-08-31")
    ].copy()
    house_duplicates = house_data.duplicated(subset="Date").sum()
    house_data = (
        house_data.drop_duplicates(subset="Date")
        .sort_values("Date")
        .reset_index(drop=True)
    )
    print("\nDuplicate house-price months:", house_duplicates)
    print("Cleaned house-price observations:", len(house_data))
    print("First month:", house_data["Date"].min().strftime("%B %Y"))
    print("Last month:", house_data["Date"].max().strftime("%B %Y"))
    display(house_data.head())

    ftse_file = args.market
    ftse_raw = pd.read_csv(ftse_file)
    print("FTSE 100 dataset loaded successfully.")
    print("Number of rows:", len(ftse_raw))
    print("\nColumn names:")
    print(ftse_raw.columns.tolist())
    print("\nFirst five rows:")
    display(ftse_raw.head())
    ftse_data = ftse_raw[["Date", "Close"]].copy()
    ftse_data.columns = ["Date", "FTSE Close"]
    ftse_data["Date"] = pd.to_datetime(ftse_data["Date"], errors="coerce")
    ftse_data["FTSE Close"] = pd.to_numeric(ftse_data["FTSE Close"], errors="coerce")
    ftse_data["Date"] = ftse_data["Date"].dt.to_period("M").dt.to_timestamp()
    print("\nMissing values before cleaning:")
    print(ftse_data.isna().sum())
    ftse_data = ftse_data.dropna(subset=["Date", "FTSE Close"])
    ftse_data = ftse_data[
        (ftse_data["Date"] >= "1991-01-01") & (ftse_data["Date"] <= "2026-08-31")
    ].copy()
    ftse_duplicates = ftse_data.duplicated(subset="Date").sum()
    ftse_data = (
        ftse_data.drop_duplicates(subset="Date")
        .sort_values("Date")
        .reset_index(drop=True)
    )
    print("\nDuplicate FTSE months:", ftse_duplicates)
    print("Cleaned FTSE observations:", len(ftse_data))
    print("First month:", ftse_data["Date"].min().strftime("%B %Y"))
    print("Last month:", ftse_data["Date"].max().strftime("%B %Y"))
    display(ftse_data.head())

    regression_data = house_data.merge(ftse_data, on="Date", how="inner")
    regression_data = regression_data.sort_values("Date").reset_index(drop=True)
    print("Number of matched months:", len(regression_data))
    print("First matched month:", regression_data["Date"].min().strftime("%B %Y"))
    print("Last matched month:", regression_data["Date"].max().strftime("%B %Y"))
    print("\nMissing values after merging:")
    print(regression_data.isna().sum())
    display(regression_data.head())

    # Compare levels, returns, and the effect of time trends

    raw_x = regression_data["House Price"]
    raw_y = regression_data["FTSE Close"]
    raw_regression = linregress(raw_x, raw_y)
    raw_r_squared = raw_regression.rvalue**2
    print("Regression Using Raw Price Levels:\n")
    print(f"Slope: {raw_regression.slope:.6f}")
    print(f"Intercept: {raw_regression.intercept:.6f}")
    print("Correlation coefficient:", f"{raw_regression.rvalue:.6f}")
    print(f"R-squared: {raw_r_squared:.6f}")
    print(f"P-value: {raw_regression.pvalue:.8e}")

    regression_data["House Return"] = regression_data["House Price"].pct_change()
    regression_data["FTSE Return"] = regression_data["FTSE Close"].pct_change()
    returns_data = regression_data.dropna(subset=["House Return", "FTSE Return"]).copy()
    print("Number of monthly return observations:", len(returns_data))
    print("\nFirst five monthly returns:")
    display(returns_data[["Date", "House Return", "FTSE Return"]].head())

    return_x = returns_data["House Return"]
    return_y = returns_data["FTSE Return"]
    return_regression = linregress(return_x, return_y)
    return_r_squared = return_regression.rvalue**2
    print("Regression Using Monthly Returns:\n")
    print(f"Slope: {return_regression.slope:.6f}")
    print(f"Intercept: {return_regression.intercept:.6f}")
    print("Correlation coefficient:", f"{return_regression.rvalue:.6f}")
    print(f"R-squared: {return_r_squared:.6f}")
    print(f"P-value: {return_regression.pvalue:.8e}")

    regression_comparison = pd.DataFrame(
        {
            "Regression": ["Raw price levels", "Monthly returns"],
            "Slope": [raw_regression.slope, return_regression.slope],
            "Intercept": [raw_regression.intercept, return_regression.intercept],
            "Correlation": [raw_regression.rvalue, return_regression.rvalue],
            "R-squared": [raw_r_squared, return_r_squared],
            "P-value": [raw_regression.pvalue, return_regression.pvalue],
        }
    )
    display(
        regression_comparison.round(
            {"Slope": 6, "Intercept": 6, "Correlation": 6, "R-squared": 6, "P-value": 8}
        )
    )

    print("Unrounded Regression P-values:\n")
    print("Raw-level regression p-value:", f"{raw_regression.pvalue:.4e}")
    print("Monthly-return regression p-value:", f"{return_regression.pvalue:.8f}")

    regression_data["Time Index"] = np.arange(len(regression_data))
    house_time_regression = linregress(
        regression_data["Time Index"], regression_data["House Price"]
    )
    ftse_time_regression = linregress(
        regression_data["Time Index"], regression_data["FTSE Close"]
    )
    house_time_r_squared = house_time_regression.rvalue**2
    ftse_time_r_squared = ftse_time_regression.rvalue**2
    time_results = pd.DataFrame(
        {
            "Series explained by time": [
                "Raw Average House Price",
                "Raw FTSE 100 Close",
            ],
            "Slope per month": [
                house_time_regression.slope,
                ftse_time_regression.slope,
            ],
            "Correlation with time": [
                house_time_regression.rvalue,
                ftse_time_regression.rvalue,
            ],
            "R-squared": [house_time_r_squared, ftse_time_r_squared],
            "P-value": [house_time_regression.pvalue, ftse_time_regression.pvalue],
        }
    )
    display(
        time_results.round(
            {
                "Slope per month": 6,
                "Correlation with time": 6,
                "R-squared": 6,
                "P-value": 8,
            }
        )
    )

    print("Unrounded Time-Regression P-values:\n")
    print("House-price p-value:", f"{house_time_regression.pvalue:.4e}")
    print("FTSE 100 p-value:", f"{ftse_time_regression.pvalue:.4e}")

    alpha = 0.05
    print("Return-Regression Hypothesis Test:\n")
    print("H0: Slope = 0")
    print("H1: Slope is not equal to 0")
    print("Significance level:", alpha)
    print(f"P-value: {return_regression.pvalue:.8f}")
    if return_regression.pvalue < alpha:
        print("\nDecision: Reject the null hypothesis.")
        print(
            "There is a statistically significant linear relationship between monthly house-price returns and FTSE returns."
        )
    else:
        print("\nDecision: Do not reject the null hypothesis.")
        print(
            "There is not enough statistical evidence of a linear relationship between monthly house-price returns and FTSE returns."
        )

    plot_data = returns_data.sort_values("House Return").copy()
    plot_data["Fitted FTSE Return"] = (
        return_regression.intercept
        + return_regression.slope * plot_data["House Return"]
    )
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.scatter(
        returns_data["House Return"],
        returns_data["FTSE Return"],
        color="steelblue",
        alpha=0.65,
        edgecolor="black",
        linewidth=0.3,
        label="Monthly observations",
    )
    ax.plot(
        plot_data["House Return"],
        plot_data["Fitted FTSE Return"],
        color="darkred",
        linewidth=2,
        label="Fitted regression line",
    )
    ax.axhline(y=0, color="grey", linestyle="--", linewidth=1)
    ax.axvline(x=0, color="grey", linestyle="--", linewidth=1)
    ax.set_title("Monthly FTSE 100 Returns Against UK House-Price Returns")
    ax.set_xlabel("Monthly house-price return")
    ax.set_ylabel("Monthly FTSE 100 return")
    ax.xaxis.set_major_formatter(PercentFormatter(xmax=1))
    ax.yaxis.set_major_formatter(PercentFormatter(xmax=1))
    ax.legend()
    ax.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()

    reversed_regression = linregress(
        returns_data["FTSE Return"], returns_data["House Return"]
    )
    reversed_r_squared = reversed_regression.rvalue**2
    reversed_results = pd.DataFrame(
        {
            "Regression": [
                "FTSE return on house return",
                "House return on FTSE return",
            ],
            "Slope": [return_regression.slope, reversed_regression.slope],
            "Intercept": [return_regression.intercept, reversed_regression.intercept],
            "Correlation": [return_regression.rvalue, reversed_regression.rvalue],
            "R-squared": [return_r_squared, reversed_r_squared],
            "P-value": [return_regression.pvalue, reversed_regression.pvalue],
        }
    )
    display(
        reversed_results.round(
            {"Slope": 6, "Intercept": 6, "Correlation": 6, "R-squared": 6, "P-value": 8}
        )
    )

    slope_product = return_regression.slope * reversed_regression.slope
    print("Product of the two slopes:", round(slope_product, 6))
    print("Correlation squared:", round(return_r_squared, 6))
    print("Difference:", round(slope_product - return_r_squared, 12))
