# Stock–Bond Co-Movement Across Market Conditions


How stable was the relationship between U.S. equities and long-duration U.S. Treasuries? The analysis compares SPY and TLT using normalized adjusted prices and a 60-trading-day rolling correlation of daily returns.

| Evidence | Result |
| :--- | ---: |
| SPY price change, Dec. 2021 to Jun. 2022 | −19.98% |
| TLT price change, Dec. 2021 to Jun. 2022 | −21.88% |
| Mean rolling correlation | 0.122 |
| Minimum / maximum rolling correlation | −0.393 / 0.561 |
| Windows with positive correlation | 69.86% |

![Rolling correlation of daily stock and bond ETF returns](figures/rolling-stock-bond-correlation.png)

**Insight.** Both ETFs fell during the first half of 2022, and the daily-return correlation changed sign over the longer observation period. A single full-period correlation can hide periods of stronger co-movement. The rolling windows overlap, so their counts are descriptive and should not be treated as independent observations.

**Implementation:** [main.py](main.py) · Source: Yahoo Finance adjusted price data.
