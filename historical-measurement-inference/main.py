"""Run the historical measurement inference experiment."""

import argparse
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats


def display(value):
    """Print tabular results in a terminal."""
    print(value)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)

    parser.add_argument(
        "--data",
        type=Path,
        default=Path(__file__).resolve().parent
        / "data"
        / "michelson_speed_of_light.json",
    )

    input_path = parser.parse_args().data

    if not input_path.is_file():

        parser.error(
            f"Missing input CSV: {input_path}. See the project README for the expected data."
        )

    # Load historical measurements and inspect distribution

    file_path = input_path
    with open(file_path, "r", encoding="utf-8") as file:
        raw_data = json.load(file)
    data = pd.DataFrame(raw_data["observations"])
    print("Dataset loaded successfully.")
    print("Source:", raw_data["source"])
    print("Description:", raw_data["description"])
    print("Number of rows:", len(data))
    print("\nColumn names:")
    print(data.columns.tolist())
    display(data.head())

    speed = pd.to_numeric(data["measured_speed_kmpersec"], errors="coerce")
    missing_measurements = speed.isna().sum()
    speed = speed.dropna()
    print("Number of valid measurements:", len(speed))
    print("Number of missing measurements:", missing_measurements)
    print("Minimum measurement:", speed.min(), "km/s")
    print("Maximum measurement:", speed.max(), "km/s")
    display(speed.head())

    population_mean = 299734.5
    alpha = 0.05
    test_type = "Two-tailed one-sample t-test"
    print("Null hypothesis: Mean = 299,734.5 km/s")
    print("Alternative hypothesis: Mean is not equal to 299,734.5 km/s")
    print("Significance level:", alpha)
    print("Type of test:", test_type)

    fig, axes = plt.subplots(1, 3, figsize=(16, 4))
    axes[0].hist(speed, bins=8, color="skyblue", edgecolor="black")
    axes[0].axvline(
        speed.mean(), color="red", linestyle="--", linewidth=2, label="Sample mean"
    )
    axes[0].set_title("Distribution of Michelson's Measurements")
    axes[0].set_xlabel("Speed of light (km/s)")
    axes[0].set_ylabel("Frequency")
    axes[0].legend()
    axes[1].boxplot(speed, patch_artist=True, boxprops={"facecolor": "lightgreen"})
    axes[1].set_title("Boxplot of Michelson's Measurements")
    axes[1].set_ylabel("Speed of light (km/s)")
    axes[1].set_xticks([1])
    axes[1].set_xticklabels(["Measurements"])
    stats.probplot(speed, dist="norm", plot=axes[2])
    axes[2].set_title("Q-Q Plot of Michelson's Measurements")
    plt.tight_layout()
    plt.show()

    shapiro_statistic, shapiro_p_value = stats.shapiro(speed)
    print("Shapiro-Wilk Normality Test:")
    print(f"W statistic: {shapiro_statistic:.5f}")
    print(f"P-value: {shapiro_p_value:.4f}")
    if shapiro_p_value < alpha:
        print("Decision: Reject the normality hypothesis.")
        print("The measurements show evidence of non-normality.")
    else:
        print("Decision: Do not reject the normality hypothesis.")
        print("There is no significant evidence against normality.")

    # Quantify and verify the difference from the reference

    sample_size = len(speed)
    sample_mean = speed.mean()
    sample_standard_deviation = speed.std(ddof=1)
    standard_error = sample_standard_deviation / np.sqrt(sample_size)
    degrees_of_freedom = sample_size - 1
    t_statistic_manual = (sample_mean - population_mean) / standard_error
    p_value_manual = 2 * stats.t.sf(abs(t_statistic_manual), df=degrees_of_freedom)
    print("One-Sample T-Test Calculations:\n")
    print(f"Sample size: {sample_size}")
    print(f"Sample mean: {sample_mean:.3f} km/s")
    print(f"Population mean: {population_mean:.3f} km/s")
    print(f"Sample standard deviation: {sample_standard_deviation:.3f} km/s")
    print(f"Standard error: {standard_error:.3f} km/s")
    print(f"Degrees of freedom: {degrees_of_freedom}")
    print(f"T statistic: {t_statistic_manual:.4f}")
    print(f"Two-tailed p-value: {p_value_manual:.8e}")

    t_statistic_scipy, p_value_scipy = stats.ttest_1samp(
        speed, popmean=population_mean, alternative="two-sided"
    )
    print("SciPy Verification:\n")
    print(f"T statistic: {t_statistic_scipy:.4f}")
    print(f"Two-tailed p-value: {p_value_scipy:.8e}")
    if p_value_scipy < alpha:
        print("\nDecision: Reject the null hypothesis.")
        print(
            "There is statistically significant evidence that Michelson's mean measurement differs from 299,734.5 km/s."
        )
    else:
        print("\nDecision: Do not reject the null hypothesis.")
        print(
            "There is not enough statistical evidence that Michelson's mean measurement differs from 299,734.5 km/s."
        )

    bias = sample_mean - population_mean
    percentage_bias = bias / population_mean * 100
    print("Bias Analysi:\n")
    print(f"Bias: {bias:.3f} km/s")
    print(f"Percentage bias: {percentage_bias:.6f}%")
