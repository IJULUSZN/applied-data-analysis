# Modeling Short-Term Rental Prices in Spain

Compare raw and log-price regression across listings in five Spanish markets and evaluate the raw-price model on held-out listings.

## Results

The raw-price model’s held-out MSE was 313,257.80 in squared price units, 1.54 times its training MSE.

![Listing Feature Correlations](figures/listing-feature-correlations.png)

## Reproduce

Place the original five-market snapshot at `data/spain_airbnb.csv`. Supply the matching snapshot to reproduce the reported numbers. The listing-level data is distributed separately.

Run from this project directory in a separate Python environment:

```bash
python -m pip install -r requirements.txt
python -m jupyter notebook analysis.ipynb
```

## Limitations

The listing snapshot is observational, prices are skewed, and a random split does not measure performance on future listings or new markets.
