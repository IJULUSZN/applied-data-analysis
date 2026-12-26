# Education Access Gaps Across Countries


How do out-of-school rates differ between primary and lower-secondary ages across countries? The analysis downloads two World Bank indicators, excludes regional aggregates, checks rate bounds and duplicates, and compares the two education levels on a matched set of countries for 2022.

| Measure | Primary age | Lower-secondary age |
| :--- | ---: | ---: |
| Countries in the matched comparison | 130 | 130 |
| Mean out-of-school rate | 6.84% | 11.41% |
| Median out-of-school rate | 3.18% | 4.77% |
| 95th percentile | 27.94% | 46.78% |

**Insight.** Both means exceeded their medians, and the gap was larger at lower-secondary age. The upper tail pulls the average upward, which makes the median and quantiles useful complements to the mean. These are country-level comparisons with equal country weights. Missing records can change the composition of the matched sample.

**Implementation:** [main.py](main.py) · Inputs are downloaded from the World Bank indicators API (`SE.PRM.UNER.ZS`, `SE.SEC.UNER.LO.ZS`). The table reflects the portfolio rerun. The earlier extract matched 138 countries, and source revisions can change coverage.
