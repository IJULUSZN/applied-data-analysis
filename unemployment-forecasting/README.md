# Unemployment Forecasting with Trend and Persistence Baselines


How well do historical trends extrapolate to later unemployment rates? The analysis uses 57 annual observations for Israel from 1969–2025. Linear and quadratic trends were fitted through 2015 and compared with a fixed 2015-level baseline over 2016–2025.

| Model | Test RMSE (percentage points) | Test MAE (percentage points) |
| :--- | ---: | ---: |
| Last training observation | **1.4649** | **1.3301** |
| Quadratic trend | 1.7677 | 1.5708 |
| Linear trend | 7.8633 | 7.8020 |

![Held-out unemployment forecasts](figures/annual-forecast-comparison.png)

**Insight.** The quadratic trend fit the historical shape better than the straight line, but persisting the last known rate gave the lowest error over the ten-year holdout. The design evaluates a fixed forecasting origin. It uses no economic covariates, so it cannot explain changes in unemployment or adapt to new information.

**Implementation:** [main.py](main.py) · Input: `israel_unemployment.csv` with columns `year` and `Value`. Pass the matching historical series with `--data PATH`.
