# DRC Ebola Outbreak Surveillance Analysis

## Objective

This project reconstructs the progression of a DRC Ebola outbreak from health-zone surveillance records. It focuses on data quality, missing reporting dates, outbreak growth, threshold crossings, and the cumulative case-fatality ratio.

## Main results

- The dataset covers 5 affected provinces and 51 affected health zones.
- The final report contains 3,973 confirmed cases and 1,801 confirmed deaths.
- The reporting window contains 83 calendar days, of which 11 are absent from the source data.
- Missingness is higher on weekends: 25.0% of expected weekend dates versus 8.5% of weekdays.
- Log-linear daily growth estimates are 5.66% for cases and 7.48% for deaths.
- The final cumulative case-fatality ratio is 45.33%.

## Methods

The analysis cleans province and health-zone labels, converts dates and numeric fields, and aggregates records by date. It constructs a complete daily index and uses time-based linear interpolation between observed cumulative totals. Per-interval arithmetic growth is compared with a log-linear trend estimate. Threshold crossings use the first date on which a cumulative total is strictly greater than the specified threshold.

## Run

```bash
pip install -r requirements.txt
jupyter notebook analysis.ipynb
```


## Data inputs

Place the original surveillance extract at `data/drc_zones_timeseries-zonal.csv`. The extract is distributed separately from this repository.


![Cumulative Deaths Vs Cases](figures/cumulative-deaths-vs-cases.png)
