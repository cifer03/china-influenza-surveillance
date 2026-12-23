# Influenza notifications and laboratory surveillance in China

Analysis code for *Influenza notifications and laboratory surveillance in China: concordant epidemic timing but divergent count growth*.

This repository compares national notifications with WHO FluNet and Chinese National Influenza Center (CNIC) laboratory series. It separates peak timing from changes in counts, testing volume and matched test positivity.

**Reproducibility.** This repository contains the analysis and plotting code. Reproduction requires 15 curated CSV files described in [INPUTS.md](INPUTS.md). The runner verifies each file against [inputs.sha256](inputs.sha256).

## Quick start

Use Python 3.12 in a clean environment. The analysis was tested with Python 3.12.16 and the versions in `requirements.txt`.

```bash
git clone https://github.com/cifer03/china-influenza-surveillance.git
cd china-influenza-surveillance
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py --help
```

On Windows PowerShell use `.venv\Scripts\Activate.ps1` to activate the environment. With the input files available, run the following commands from the repository root.

```bash
python run.py /path/to/inputs --check-only
python run.py /path/to/inputs --output results
```

Supply a directory containing the 15 CSVs, its parent if they are under `data/`, or a ZIP file containing the same files. The runner verifies file bytes before computation and reads only named inputs. Use a new output directory for each run. Add `--no-figures` to run numerical checks alone. Do not use Python's optimisation flags, which disable the regression checks.

**Data access.** See [input provenance and file guide](INPUTS.md). The curated inputs can be requested from the corresponding authors subject to the original providers’ redistribution conditions. Current exports can differ from the archived release. Re-saving CSVs can change line endings or encoding and invalidate the hashes.

## Analysis map

| Module | Purpose | Main outputs |
| --- | --- | --- |
| `src/unify.py` | Align weeks to Thursday or Monday, aggregate seasons, compute count ratios and timing | month16, season16, peak16, ratio30, correlation |
| `src/boot.py` | Trend and harmonic adjustment, calendar-month and volume sensitivity, paired circular block resampling, season omissions | bootstrap17, omit17 |
| `src/peaks.py` | Regional peak weeks, pooled positivity and qualifying summer–winter pairs | grid17, lags17, peak_summary |
| `src/extra17.py` | Field coverage, alternative windows and seasonal summaries | coverage17, leavegrowth, seasonal_peaks |
| `src/tables.py` | Four starting months crossed with two week assignments | windows17 |
| `src/context.py` | Seven disease-specific annual comparisons, profiles, January–June comparisons and errors from archived forecasts | annual_ratios, monthly_profiles, first_half, forecast_errors |
| `src/verify.py` | Seasonal ranks, historical correlations and selected numerical regression tests | seasonal_ranks, historical_r |
| `src/draw.py` | Four main and six supplementary figures | PDF and PNG files, combined PDF |

CSV outputs are written under `results/data/`, alongside working copies of the inputs. Individual figures are in `results/figures/`. The combined PDF is saved in the root of the output directory. Keep the output directory outside version control.

## Interpretation and reproducibility

- The principal July–June comparison uses 2014/15–2018/19 and 2023/24–2025/26. The regional extension covers 2010/11–2025/26. Calendar-year comparisons use each disease's own reference mean.
- The primary month assignment uses Thursday. Monday is a sensitivity analysis. Missing weeks remain missing. The original FluNet extract and a later extract are distinguished in the panel.
- Pooled CNIC positivity uses positive and tested specimens from the same reporting tables. FluNet processed specimens and chart-derived positive counts have different denominator limitations.
- Each resampling block length uses 4,000 replicates. The seed is 20260916. The script order, model order and random draws are preserved from the frozen analysis.
- The analysis starts from curated surveillance data, chart measurements and archived forecasts. Figure labels, axes and annotations reflect the study periods.
- To document a reproduction, record the Git commit (`git rev-parse HEAD`) and retain the input checksums and software versions from that commit.

Run `python -m unittest discover -s tests -v` for small mathematical and input-validation tests without surveillance data.
