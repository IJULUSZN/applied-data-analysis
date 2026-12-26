# Estimating the Effect of Feed Type on Chick Weight

Compare casein and soybean feed groups with descriptive statistics, confidence intervals, and hypothesis tests.

## Results

In 26 observations, mean weight was 323.583 g in the casein group and 246.429 g in the soybean group, an observed difference of 77.155 g.

![Feed Weight Distributions](figures/feed-weight-distributions.png)

## Reproduce

Prepare `data/chickwts_casein_soybean.csv` from the R `datasets::chickwts` dataset. Retain the casein and soybean groups and name the columns `feed` and `chick_weight_g`.

Run from this project directory in a separate Python environment:

```bash
python -m pip install -r requirements.txt
python -m jupyter notebook analysis.ipynb
```

## Limitations

The comparison uses two small groups from a historical experiment. Conclusions are limited to the conditions and groups represented in the data.
