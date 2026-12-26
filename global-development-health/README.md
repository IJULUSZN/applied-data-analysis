# Income, Child Malnutrition, and Fertility

## Objective

This project examines how national income relates to child underweight prevalence and fertility. It also tests whether a logarithmic GDP scale provides a clearer description than the ordinary scale and measures how fertility shifted between 2000 and 2020.

## Main results from the preserved analysis

- The cleaned malnutrition sample contains 1,116 country-year observations from 161 countries and 42 years.
- Reporting is uneven, with the highest matched coverage in 2000 at 55 observations.
- Fertility and ordinary GDP per capita have a correlation of -0.400 in the 2020 sample.
- Fertility and log GDP per capita have a stronger correlation of -0.758.
- Mean fertility declined from 3.300 births per woman in 2000 to 2.584 in 2020.
- The share of countries below replacement-level fertility increased from 35.05% to 50.00%.

## Methods

The notebook downloads World Bank indicators through a paginated API function and joins them using country code and year. World Bank aggregates, missing observations, invalid percentages, non-positive GDP values, and duplicate country-year records are excluded. The fertility comparison uses the same countries in both years, preventing changes in country coverage from driving the result.

## Reproducibility note

The project downloads current World Bank API data when run. Historical records can be revised, so a future run may differ slightly from the preserved results above.

## Run

```bash
pip install -r requirements.txt
jupyter notebook analysis.ipynb
```



![Fertility Ecdf](figures/fertility-ecdf.png)
