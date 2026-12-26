# UK Housing and Equity Market Co-Movement


Do UK house prices and the FTSE 100 move together month to month? The analysis aligns monthly observations, fits regressions on both raw levels and percentage changes, and checks how strongly each level series follows time.

| Comparison | Correlation | R² |
| :--- | ---: | ---: |
| House prices and FTSE 100 levels | 0.8305 | 0.6897 |
| Monthly housing and equity returns | 0.0186 | 0.0003 |
| House price levels versus time | 0.9789 | 0.9583 |
| FTSE 100 levels versus time | 0.8676 | 0.7528 |

![Monthly housing and FTSE returns with a fitted regression line](figures/monthly-return-regression.png)

**Insight.** The strong level association all but disappears in monthly returns. The slope test for the return regression had a p-value of **0.7020**. The shared time trend makes the level correlation weak evidence of short-run co-movement. Reversing the regression changed the slope but preserved correlation and R², which is expected for simple regression with an intercept.

**Implementation:** [main.py](main.py) · Supply the monthly housing workbook with `--data PATH` and the FTSE 100 closing-price CSV with `--market PATH`.
