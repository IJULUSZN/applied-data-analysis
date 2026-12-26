# Monthly Equity Forecasting Benchmark


Do more complex models improve one-month forecasts of Procter & Gamble's monthly closing price? This benchmark compares two moving averages, SARIMA, and an LSTM on 36 chronologically held-out months. It evaluates each one-step forecast before revealing that month's actual price.

## Held-out results

| Model | MAE | RMSE |
| :--- | ---: | ---: |
| Last observed price (SMA-1) | **6.1700** | **8.0383** |
| SARIMA | 6.6808 | 8.6323 |
| LSTM | 8.4261 | 9.4389 |
| Twelve-month moving average | 8.8777 | 10.0595 |

![Rolling one-month forecasts against observed closing prices](figures/rolling-forecast-comparison.png)

**Insight.** A training-period AIC search selected SARIMA(2,1,2) × (0,1,1,12), but last-value persistence gave the lowest held-out error. A better training-period statistical fit did not translate into a better price forecast. The LSTM also had substantial error despite using the preceding 12 months as input.

The recorded sample runs from January 1985 to October 2026. The evaluation uses unadjusted closing prices and a single issuer. It does not measure trading performance or forecast returns.

**Implementation:** [main.py](main.py) · Source: Yahoo Finance monthly closing prices. The code fixes the end of the historical evaluation window.
