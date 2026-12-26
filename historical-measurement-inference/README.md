# Statistical Inference for a Historical Measurement Series


How far did Michelson's first experimental series deviate from the supplied reference for the speed of light in air? The analysis uses 20 historical measurements. It checks the sample distribution, calculates a two-sided one-sample t-test directly, and verifies the result with SciPy.

| Measure | Result |
| :--- | ---: |
| Sample mean | 299,909.0 km/s |
| Reference | 299,734.5 km/s |
| Observed difference | +174.5 km/s |
| Two-sided t-test p-value | 4.86 × 10⁻⁷ |
| Shapiro–Wilk p-value | 0.0988 |

![Histogram, boxplot, and normal Q-Q plot of historical measurements](figures/measurement-diagnostics.png)

**Insight.** The data show a small relative offset (0.0582%) that is large compared with the estimated sampling variability. The significance test detects the discrepancy. It does not identify calibration error or establish independence across the runs.

**Implementation:** [main.py](main.py) · The historical records are derived from experiment 1 of the R `datasets::morley` series. Supply the matching JSON extract with `--data PATH`.
