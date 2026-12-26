# Factor Structure and Clusters in Dow Jones Returns

Use PCA and hierarchical clustering to study co-movement among 30 Dow Jones stocks.

## Results

The original return panel needed 26 principal components to reach 95% explained variance. The four-cluster solution included a group of eight stocks concentrated in health care and consumer staples.

![Explained Variance](figures/explained-variance.png)

![Clustered Correlations](figures/clustered-correlations.png)

![Pca Stock Clusters](figures/pca-stock-clusters.png)

## Reproduce

Prices are downloaded from Yahoo Finance through yfinance using the ticker list and date range in the notebook. Historical availability may differ on rerun.

Run from this project directory in a separate Python environment:

```bash
python -m pip install -r requirements.txt
python -m jupyter notebook analysis.ipynb
```

## Limitations

The results depend on the chosen ticker universe, date range, and use of unadjusted closing prices. The analysis is descriptive.
