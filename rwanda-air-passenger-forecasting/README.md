# Forecasting Rwanda’s Air Passenger Traffic

Fit a historical linear trend to World Bank air-passenger data and evaluate its forecasts on later years.

## Results

The held-out RMSE was 545,626 passengers and R² was −0.8154. Recorded passenger volume fell 57.65% from 2019 to 2020.

![Held Out Forecast](figures/held-out-forecast.png)

| Measure | Value |
| :--- | ---: |
| Held-out mean absolute error | 476,313 passengers |
| Held-out RMSE | 545,626 passengers |
| Held-out R² | −0.8154 |
| Passenger change, 2019 to 2020 | −57.65% |

The negative held-out R² indicates that the forecast's squared error exceeded the variation around the test-period mean. The large 2020 disruption illustrates the limits of extrapolating a single linear trend.

## Reproduce

The notebook fetches World Bank indicator `IS.AIR.PSGR` for Rwanda and caches it in `data/`. Source revisions can change a rerun.

Run from this project directory in a separate Python environment:

```bash
python -m pip install -r requirements.txt
python -m jupyter notebook analysis.ipynb
```

## Limitations

The annual series is short and the test period includes a major disruption. A single trend cannot capture abrupt changes in demand.
