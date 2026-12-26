# Comparable Commodity Price Indices


How much does calendar alignment change a comparison of wheat, crude oil, and gold futures? The analysis rebases the three price series to 100 on their first common date and compares an inner join against the union of dates with forward-filled prices.

| Calendar strategy | Matched dates |
| :--- | ---: |
| Any series trades, forward-fill gaps | 6,547 |
| All three series have observations | 6,492 |

![Rebased wheat, crude oil, and gold on their common trading dates](figures/common-calendar.png)

**Insight.** The outer-join approach retained 55 additional dates. The two methods shared the same starting date and the extreme dates in the recorded sample. Crude oil's index reached **−112.66** on April 20, 2020, so a positive-only transform would discard a material event. Forward-filling carries older quotes across missing dates and is appropriate here as a sensitivity comparison. The series are quoted futures prices and do not represent realized investor returns.

**Implementation:** [main.py](main.py) · Source: Yahoo Finance futures closes for `ZW=F`, `CL=F`, and `GC=F`.
