# Applied Data Analysis

Statistical investigations in public health, international development, transport, housing, and financial markets. The projects cover data integration, inference, feature analysis, and forecasting.

## Projects

| Project | Scope |
| :--- | :--- |
| [Ebola Surveillance Reporting in the DRC](./drc-ebola-surveillance) | Health-zone aggregation, reporting-gap diagnostics, and sensitivity to growth estimators. |
| [Income, Nutrition, and Fertility Across Countries](./global-development-health) | World Bank data engineering and matched-country comparisons over time. |
| [Well-Being and Corruption Across Countries](./hpi-cpi-country-rankings) | Country harmonization and comparison of indicator scores and ranks. |
| [Estimating the Effect of Feed Type on Chick Weight](./feed-trial-statistical-inference) | Compare casein and soybean feed groups with descriptive statistics, confidence intervals, and hypothesis tests. |
| [Forecasting Rwanda’s Air Passenger Traffic](./rwanda-air-passenger-forecasting) | Fit a historical linear trend to World Bank air-passenger data and evaluate its forecasts on later years. |
| [Modeling Short-Term Rental Prices in Spain](./spanish-rental-price-modeling) | Compare raw and log-price regression across listings in five Spanish markets and evaluate the raw-price model on held-out listings. |
| [Factor Structure and Clusters in Dow Jones Returns](./dow-jones-return-structure) | Use PCA and hierarchical clustering to study co-movement among 30 Dow Jones stocks. |

## Quick start

Each project documents its data, dependencies, results, and limitations. Install the project's requirements and open its notebook from that project directory.

```bash
python -m pip install -r requirements.txt
python -m jupyter notebook analysis.ipynb
```
