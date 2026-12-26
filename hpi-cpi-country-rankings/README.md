# Happy Planet Index and Corruption Perceptions

## Objective

This project examines whether sustainable wellbeing and corruption perceptions produce similar country rankings. It also demonstrates why stable ISO country codes are safer than country names when combining international datasets.

## Main results

- Country-name matching produces 130 matched countries; ISO-code matching produces 134.
- The HPI and CPI ranks have weak Pearson and Spearman correlations of 0.045 and 0.050.
- The score correlation is also weak at 0.056.
- CPI score is more strongly associated with life expectancy (0.679), wellbeing (0.602), and ecological footprint (0.734) than with the combined HPI score.
- Nicaragua and Singapore have the largest ranking disagreements in opposite directions in the matched sample.

## Methods

The analysis inspects both workbooks, selects the 2025 country tables, standardizes country-name keys, and compares name-based matching with ISO-based matching. Pearson correlation measures linear score relationships, while Spearman correlation measures rank agreement. Rank gaps are calculated within the matched sample and interpreted alongside the underlying HPI components.

## Limitations

The indices measure different concepts, and correlation does not imply causation. CPI is a perception-based governance indicator, while HPI combines wellbeing, longevity, and ecological impact.

## Run

```bash
pip install -r requirements.txt
jupyter notebook analysis.ipynb
```


## Data inputs

Obtain the Happy Planet Index public data workbook and the Transparency International CPI 2025 data. The notebook expects the original HPI workbook and the prepared CPI workbook named `data/CPI2025_clean.xlsx`. See the load cell for the sheet and columns. The workbooks are distributed separately.


![Hpi Cpi Ranks](figures/hpi-cpi-ranks.png)
