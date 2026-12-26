"""Run the unemployment forecasting experiment."""

import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error


def display(value):
    """Print tabular results in a terminal."""
    print(value)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)

    parser.add_argument(
        "--data",
        type=Path,
        default=Path(__file__).resolve().parent / "data" / "israel_unemployment.csv",
    )

    input_path = parser.parse_args().data

    if not input_path.is_file():

        parser.error(
            f"Missing input CSV: {input_path}. See the project README for the expected data."
        )

    # Build the historical annual series

    unemployment_file = input_path
    unemployment_data = pd.read_csv(unemployment_file)
    print("Dataset loaded successfully.")
    print("Number of rows:", len(unemployment_data))
    print("Columns:", unemployment_data.columns.tolist())
    display(unemployment_data.head())
    display(unemployment_data.tail())

    unemployment_data = unemployment_data[["year", "Value"]].copy()
    unemployment_data = unemployment_data.rename(
        columns={"year": "Year", "Value": "Unemployment_rate"}
    )
    unemployment_data["Year"] = pd.to_numeric(
        unemployment_data["Year"], errors="coerce"
    )
    unemployment_data["Unemployment_rate"] = pd.to_numeric(
        unemployment_data["Unemployment_rate"], errors="coerce"
    )
    print("Missing values before cleaning:")
    print(unemployment_data.isna().sum())
    unemployment_data = (
        unemployment_data.dropna()
        .drop_duplicates(subset="Year")
        .sort_values("Year")
        .reset_index(drop=True)
    )
    unemployment_data["Year"] = unemployment_data["Year"].astype(int)
    print("\nFirst year:", unemployment_data["Year"].min())
    print("Last year:", unemployment_data["Year"].max())
    print("Number of clean observations:", len(unemployment_data))
    print("Duplicated years:", unemployment_data["Year"].duplicated().sum())
    display(unemployment_data.head())

    expected_years = set(
        range(unemployment_data["Year"].min(), unemployment_data["Year"].max() + 1)
    )
    available_years = set(unemployment_data["Year"])
    missing_years = sorted(expected_years - available_years)
    print("Number of missing years:", len(missing_years))
    print("Missing years:", missing_years)

    plt.figure(figsize=(13, 7))
    plt.plot(
        unemployment_data["Year"],
        unemployment_data["Unemployment_rate"],
        color="navy",
        marker="o",
        markersize=4,
        linewidth=2,
        label="Actual unemployment rate",
    )
    plt.title("Israel Annual Unemployment Rate, 1969–2025")
    plt.xlabel("Year")
    plt.ylabel("Unemployment rate (% of labour force)")
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.show()

    def calculate_accuracy(actual, predicted):
        errors = actual - predicted
        rmse = np.sqrt(np.mean(errors**2))
        mae = np.mean(np.abs(errors))
        return (rmse, mae)

    # Fit trend models and evaluate a chronological holdout

    first_year = unemployment_data["Year"].min()
    unemployment_data["Time"] = unemployment_data["Year"] - first_year
    display(unemployment_data.head())

    X_full_linear = unemployment_data[["Time"]]
    y_full = unemployment_data["Unemployment_rate"]
    full_linear_model = LinearRegression()
    full_linear_model.fit(X_full_linear, y_full)
    unemployment_data["Linear_full_prediction"] = full_linear_model.predict(
        X_full_linear
    )
    full_linear_rmse, full_linear_mae = calculate_accuracy(
        y_full, unemployment_data["Linear_full_prediction"]
    )
    linear_intercept = full_linear_model.intercept_
    linear_slope = full_linear_model.coef_[0]
    print("Full-Sample Linear Model:\n")
    print(f"Intercept: {linear_intercept:.6f}")
    print(f"Slope: {linear_slope:.6f} percentage points per year")
    print(f"RMSE: {full_linear_rmse:.4f} percentage points")
    print(f"MAE: {full_linear_mae:.4f} percentage points")

    plt.figure(figsize=(13, 7))
    plt.plot(
        unemployment_data["Year"],
        unemployment_data["Unemployment_rate"],
        color="black",
        marker="o",
        markersize=4,
        linewidth=2,
        label="Actual unemployment rate",
    )
    plt.plot(
        unemployment_data["Year"],
        unemployment_data["Linear_full_prediction"],
        color="red",
        linestyle="--",
        linewidth=2,
        label="Linear prediction",
    )
    plt.title("Actual and Linear Predicted Unemployment Rates")
    plt.xlabel("Year")
    plt.ylabel("Unemployment rate (%)")
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.show()

    unemployment_data["Time_squared"] = unemployment_data["Time"] ** 2
    X_full_quadratic = unemployment_data[["Time", "Time_squared"]]
    full_quadratic_model = LinearRegression()
    full_quadratic_model.fit(X_full_quadratic, y_full)
    unemployment_data["Quadratic_full_prediction"] = full_quadratic_model.predict(
        X_full_quadratic
    )
    full_quadratic_rmse, full_quadratic_mae = calculate_accuracy(
        y_full, unemployment_data["Quadratic_full_prediction"]
    )
    quadratic_intercept = full_quadratic_model.intercept_
    quadratic_time_coefficient = full_quadratic_model.coef_[0]
    quadratic_squared_coefficient = full_quadratic_model.coef_[1]
    print("Full-Sample Quadratic Model:\n")
    print(f"Intercept: {quadratic_intercept:.6f}")
    print("Time coefficient:", f"{quadratic_time_coefficient:.6f}")
    print("Time-squared coefficient:", f"{quadratic_squared_coefficient:.6f}")
    print(f"RMSE: {full_quadratic_rmse:.4f} percentage points")
    print(f"MAE: {full_quadratic_mae:.4f} percentage points")

    plt.figure(figsize=(13, 7))
    plt.plot(
        unemployment_data["Year"],
        unemployment_data["Unemployment_rate"],
        color="black",
        marker="o",
        markersize=4,
        linewidth=2,
        label="Actual unemployment rate",
    )
    plt.plot(
        unemployment_data["Year"],
        unemployment_data["Quadratic_full_prediction"],
        color="green",
        linestyle="--",
        linewidth=2,
        label="Quadratic prediction",
    )
    plt.title("Actual and Quadratic Predicted Unemployment Rates")
    plt.xlabel("Year")
    plt.ylabel("Unemployment rate (%)")
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.show()

    training_data = unemployment_data.iloc[:-10].copy()
    test_data = unemployment_data.iloc[-10:].copy()
    print(
        "Training period:",
        training_data["Year"].min(),
        "to",
        training_data["Year"].max(),
    )
    print("Test period:", test_data["Year"].min(), "to", test_data["Year"].max())
    print("Training observations:", len(training_data))
    print("Test observations:", len(test_data))

    training_linear_model = LinearRegression()
    training_linear_model.fit(
        training_data[["Time"]], training_data["Unemployment_rate"]
    )
    test_data["Linear_test_prediction"] = training_linear_model.predict(
        test_data[["Time"]]
    )
    linear_test_rmse, linear_test_mae = calculate_accuracy(
        test_data["Unemployment_rate"], test_data["Linear_test_prediction"]
    )
    print("Linear Test Results:\n")
    print(f"RMSE: {linear_test_rmse:.4f} percentage points")
    print(f"MAE: {linear_test_mae:.4f} percentage points")

    training_quadratic_model = LinearRegression()
    training_quadratic_model.fit(
        training_data[["Time", "Time_squared"]], training_data["Unemployment_rate"]
    )
    test_data["Quadratic_test_prediction"] = training_quadratic_model.predict(
        test_data[["Time", "Time_squared"]]
    )
    quadratic_test_rmse, quadratic_test_mae = calculate_accuracy(
        test_data["Unemployment_rate"], test_data["Quadratic_test_prediction"]
    )
    print("Quadratic Test Results:\n")
    print(f"RMSE: {quadratic_test_rmse:.4f} percentage points")
    print(f"MAE: {quadratic_test_mae:.4f} percentage points")

    last_training_value = training_data.iloc[-1]["Unemployment_rate"]
    test_data["Naive_prediction"] = last_training_value
    naive_test_rmse, naive_test_mae = calculate_accuracy(
        test_data["Unemployment_rate"], test_data["Naive_prediction"]
    )
    print("Last known training value:", f"{last_training_value:.3f}%")
    print("Naive RMSE:", f"{naive_test_rmse:.4f} percentage points")
    print("Naive MAE:", f"{naive_test_mae:.4f} percentage points")

    test_model_comparison = pd.DataFrame(
        {
            "Model": ["Linear", "Quadratic", "Naive"],
            "Test RMSE": [linear_test_rmse, quadratic_test_rmse, naive_test_rmse],
            "Test MAE": [linear_test_mae, quadratic_test_mae, naive_test_mae],
        }
    )
    test_model_comparison = test_model_comparison.sort_values("Test RMSE").reset_index(
        drop=True
    )
    display(test_model_comparison.round(4))
    best_test_model = test_model_comparison.loc[0, "Model"]
    print("Model with the lowest test RMSE:", best_test_model)

    test_prediction_table = test_data[
        [
            "Year",
            "Unemployment_rate",
            "Linear_test_prediction",
            "Quadratic_test_prediction",
            "Naive_prediction",
        ]
    ].copy()
    display(test_prediction_table.round(3))

    plt.figure(figsize=(13, 7))
    plt.plot(
        test_data["Year"],
        test_data["Unemployment_rate"],
        color="black",
        marker="o",
        linewidth=2.5,
        label="Actual unemployment rate",
    )
    plt.plot(
        test_data["Year"],
        test_data["Linear_test_prediction"],
        color="red",
        marker="s",
        linestyle="--",
        linewidth=2,
        label="Linear prediction",
    )
    plt.plot(
        test_data["Year"],
        test_data["Quadratic_test_prediction"],
        color="green",
        marker="^",
        linestyle="--",
        linewidth=2,
        label="Quadratic prediction",
    )
    plt.plot(
        test_data["Year"],
        test_data["Naive_prediction"],
        color="blue",
        marker="D",
        linestyle=":",
        linewidth=2,
        label="Naive prediction",
    )
    plt.title("Actual and Predicted Unemployment Rates, 2016–2025")
    plt.xlabel("Year")
    plt.ylabel("Unemployment rate (%)")
    plt.xticks(test_data["Year"])
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.show()

    horizon_results = []
    for horizon in [1, 2, 3]:
        test_row = test_data.iloc[horizon - 1]
        actual_value = test_row["Unemployment_rate"]
        absolute_error = abs(actual_value - last_training_value)
        horizon_results.append(
            {
                "Forecast horizon": horizon,
                "Forecast year": int(test_row["Year"]),
                "Actual rate": actual_value,
                "Naive prediction": last_training_value,
                "Absolute error": absolute_error,
            }
        )
    horizon_error_table = pd.DataFrame(horizon_results)
    display(horizon_error_table.round(3))
