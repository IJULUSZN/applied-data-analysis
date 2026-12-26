"""Run the education access distribution experiment."""

import time
import pandas as pd
import requests


def display(value):
    """Print tabular results in a terminal."""
    print(value)


if __name__ == "__main__":

    # Download and harmonize country indicators

    def download_WB_indicator(indicator_code, column_name):
        url = f"https://api.worldbank.org/v2/country/all/indicator/{indicator_code}"
        all_observations = []
        page = 1
        total_pages = 1
        while page <= total_pages:
            parameters = {
                "format": "json",
                "per_page": 5000,
                "date": "1960:2026",
                "page": page,
            }
            for attempt in range(5):
                resp = requests.get(url, params=parameters, timeout=60)
                if resp.status_code == 200:
                    break
                print(f"Page {page} failed. Trying again ({attempt + 1}/5)...")
                time.sleep(2)
            resp.raise_for_status()
            resp_data = resp.json()
            total_pages = resp_data[0]["pages"]
            all_observations.extend(resp_data[1])
            print(f"Downloaded page {page} of {total_pages}")
            page = page + 1
        records = []
        for observation in all_observations:
            records.append(
                {
                    "Country": observation["country"]["value"],
                    "Country Code": observation["countryiso3code"],
                    "Year": int(observation["date"]),
                    column_name: observation["value"],
                }
            )
        indicator_data = pd.DataFrame(records)
        return indicator_data

    country_url = "https://api.worldbank.org/v2/country"
    country_parameters = {"format": "json", "per_page": 400}
    country_resp = requests.get(country_url, params=country_parameters, timeout=120)
    country_resp.raise_for_status()
    country_json = country_resp.json()
    country_records = country_json[1]
    country_info = []
    for country in country_records:
        country_info.append(
            {
                "Country Code": country["id"],
                "Country Name": country["name"],
                "Region": country["region"]["value"],
                "Income Level": country["incomeLevel"]["value"],
            }
        )
    country_info = pd.DataFrame(country_info)
    print("Country metadata downloaded:")
    display(country_info.head())

    country_info = country_info[country_info["Region"] != "Aggregates"].copy()
    print(
        "Countries/economies remaining after removing aggregates:",
        country_info["Country Code"].nunique(),
    )
    print("\nRegions:")
    print(sorted(country_info["Region"].unique()))
    print("\nIncome levels:")
    print(sorted(country_info["Income Level"].unique()))

    pry_code = "SE.PRM.UNER.ZS"
    sec_code = "SE.SEC.UNER.LO.ZS"
    pry_data = download_WB_indicator(pry_code, "Primary out-of-school rate")
    sec_data = download_WB_indicator(sec_code, "Lower-secondary out-of-school rate")
    print("Primary-school records downloaded:", len(pry_data))
    print("Lower-secondary records downloaded:", len(sec_data))

    # Validate rates and compare matched distributions

    pry_2022 = pry_data[pry_data["Year"] == 2022].copy()
    sec_2022 = sec_data[sec_data["Year"] == 2022].copy()
    print("Primary rows for 2022 before cleaning:")
    print(len(pry_2022))
    print("\nLower-secondary rows for 2022 before cleaning:")
    print(len(sec_2022))
    display(pry_2022.head())
    display(sec_2022.head())

    pry_2022 = pd.merge(
        pry_2022,
        country_info[["Country Code", "Region", "Income Level"]],
        on="Country Code",
        how="inner",
    )
    sec_2022 = pd.merge(
        sec_2022,
        country_info[["Country Code", "Region", "Income Level"]],
        on="Country Code",
        how="inner",
    )
    print("Primary rows after excluding aggregates:")
    print(len(pry_2022))
    print("\nLower-secondary rows after excluding aggregates:")
    print(len(sec_2022))

    pry_duplicates = pry_2022.duplicated(subset=["Country Code", "Year"]).sum()
    pry_missing = pry_2022["Primary out-of-school rate"].isna().sum()
    pry_invalid = (
        (pry_2022["Primary out-of-school rate"] < 0)
        | (pry_2022["Primary out-of-school rate"] > 100)
    ).sum()
    print("Primary-school cleaning checks:")
    print("Duplicate country-year rows:", pry_duplicates)
    print("Missing values:", pry_missing)
    print("Values outside 0 to 100:", pry_invalid)
    pry_clean = pry_2022.drop_duplicates(subset=["Country Code", "Year"]).copy()
    pry_clean = pry_clean.dropna(subset=["Primary out-of-school rate"])
    pry_clean = pry_clean[
        pry_clean["Primary out-of-school rate"].between(0, 100)
    ].copy()
    pry_clean = pry_clean.sort_values("Country").reset_index(drop=True)
    print("\nValid primary-school countries:")
    print(pry_clean["Country Code"].nunique())
    display(pry_clean.head())

    sec_duplicates = sec_2022.duplicated(subset=["Country Code", "Year"]).sum()
    sec_missing = sec_2022["Lower-secondary out-of-school rate"].isna().sum()
    sec_invalid = (
        (sec_2022["Lower-secondary out-of-school rate"] < 0)
        | (sec_2022["Lower-secondary out-of-school rate"] > 100)
    ).sum()
    print("Lower-secondary cleaning checks:")
    print("Duplicate country-year rows:", sec_duplicates)
    print("Missing values:", sec_missing)
    print("Values outside 0 to 100:", sec_invalid)
    sec_clean = sec_2022.drop_duplicates(subset=["Country Code", "Year"]).copy()
    sec_clean = sec_clean.dropna(subset=["Lower-secondary out-of-school rate"])
    sec_clean = sec_clean[
        sec_clean["Lower-secondary out-of-school rate"].between(0, 100)
    ].copy()
    sec_clean = sec_clean.sort_values("Country").reset_index(drop=True)
    print("\nValid lower-secondary countries:")
    print(sec_clean["Country Code"].nunique())
    display(sec_clean.head())

    valid_country_counts = pd.DataFrame(
        {
            "Indicator": [
                "Primary-school-age children",
                "Lower-secondary-school-age adolescents",
            ],
            "Valid countries in 2022": [
                pry_clean["Country Code"].nunique(),
                sec_clean["Country Code"].nunique(),
            ],
        }
    )
    display(valid_country_counts)

    pry_for_merge = pry_clean[["Country", "Country Code", "Primary out-of-school rate"]]
    sec_for_merge = sec_clean[["Country Code", "Lower-secondary out-of-school rate"]]
    education_comparison = pd.merge(
        pry_for_merge,
        sec_for_merge,
        on="Country Code",
        how="inner",
        validate="one_to_one",
    )
    print("Countries with both indicators:")
    print(len(education_comparison))
    display(education_comparison.head())

    pry_values = education_comparison["Primary out-of-school rate"]
    sec_values = education_comparison["Lower-secondary out-of-school rate"]
    statistics_table = pd.DataFrame(
        {
            "Statistic": [
                "Number of countries",
                "Mean",
                "Median",
                "Standard deviation",
                "5th percentile",
                "25th percentile",
                "75th percentile",
                "95th percentile",
            ],
            "Primary school": [
                pry_values.count(),
                pry_values.mean(),
                pry_values.median(),
                pry_values.std(),
                pry_values.quantile(0.05),
                pry_values.quantile(0.25),
                pry_values.quantile(0.75),
                pry_values.quantile(0.95),
            ],
            "Lower secondary": [
                sec_values.count(),
                sec_values.mean(),
                sec_values.median(),
                sec_values.std(),
                sec_values.quantile(0.05),
                sec_values.quantile(0.25),
                sec_values.quantile(0.75),
                sec_values.quantile(0.95),
            ],
        }
    )
    statistics_table[["Primary school", "Lower secondary"]] = statistics_table[
        ["Primary school", "Lower secondary"]
    ].round(2)
    display(statistics_table)

    mean_median_comparison = pd.DataFrame(
        {
            "Indicator": ["Primary school", "Lower secondary"],
            "Mean": [pry_values.mean(), sec_values.mean()],
            "Median": [pry_values.median(), sec_values.median()],
        }
    )
    mean_median_comparison["Mean minus median"] = (
        mean_median_comparison["Mean"] - mean_median_comparison["Median"]
    )
    mean_median_comparison = mean_median_comparison.round(2)
    display(mean_median_comparison)

    spread_table = pd.DataFrame(
        {
            "Indicator": ["Primary school", "Lower secondary"],
            "25th percentile": [pry_values.quantile(0.25), sec_values.quantile(0.25)],
            "75th percentile": [pry_values.quantile(0.75), sec_values.quantile(0.75)],
            "95th percentile": [pry_values.quantile(0.95), sec_values.quantile(0.95)],
        }
    )
    spread_table["IQR"] = (
        spread_table["75th percentile"] - spread_table["25th percentile"]
    )
    spread_table["Upper-tail spread"] = (
        spread_table["95th percentile"] - spread_table["75th percentile"]
    )
    spread_table = spread_table.round(2)
    display(spread_table)
