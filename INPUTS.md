# Input provenance and file guide

The public starting points are [WHO FluNet](https://www.who.int/tools/flunet), the [Chinese National Influenza Center weekly archive](https://ivdc.chinacdc.cn/cnic/zyzx/lgzb/), the [China CDC weekly reports](https://www.chinacdc.cn/jksj/jksj04_14249/) and [national notification bulletins](https://www.ndcpa.gov.cn/). Annual statistical yearbooks supplement the bulletins. These sites supply source records rather than the harmonised CSVs required by the runner.

Use the exact CSVs identified in `inputs.sha256`. The runner accepts the authors' input-only archive as well as the original frozen archive with the same files under `data/`. No other archive members are needed.

| File | Role |
| --- | --- |
| national_monthly.csv | Monthly national counts by disease, January 2006–June 2026 |
| annual_counts.csv | Annual publications and independently summed monthly counts, 2006–2025 |
| archived_forecast_predictions.csv | Archived observations and predictions for the 12- and 36-month error calculations |
| panel.csv | Weekly calendar, surveillance counts, original and updated extract fields |
| WHO.csv | China-coded FluNet records for type and lineage composition |
| paired.csv | Aligned weekly type counts |
| regional.csv | Regional CNIC test counts, detections, types and lineage fields |
| boundary.csv | Additional boundary observations for week reassignment |
| extend.csv | Flanking observations for regional peak sensitivity |
| pixels.csv | Archived measurements of weekly bars in retrospective charts |
| read16.csv | Chart release selection for each season |
| edge.csv | Chart measurements at season boundaries |
| window_config.csv | Dates for the eight alternative start-month comparisons |
| influenza_sensitivity_30.csv | Season sets and archived reference values for cross-checking ratios |
| influenza_bootstrap.csv | Archived FluNet estimates for cross-checking the recomputed block intervals |

## Conventions

- A season labelled 2023 starts in July 2023 in the primary analysis. ISO week numbers are encoded as YYYYWW. The labels 周四归月 and 周一归月 refer to Thursday and Monday assignment, respectively.
- The original 17 September 2026 FluNet snapshot uses `Sep_INF_ALL` and `Sep_SPEC_PROCESSED_NB` in the harmonised series. The 2026 W36 observation cutoff and the 2026 W50 retrospective chart release refer to different dates.
- Figures use a fixed snapshot. Source totals are retained when reported components disagree. Negative regional residuals are marked by a dagger in the composition figure.
- Statistical checks in the code include expected values. These checks compare recomputed results against the frozen release. The two archived comparison files do not replace the estimation steps.
- For a reproducibility request, include the Git commit and its `inputs.sha256` manifest. Preserve the original CSV bytes. The results directory contains copies of the input files, including derived source fields.
