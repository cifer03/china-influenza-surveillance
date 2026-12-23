"""Disease-specific calendar comparisons, profiles and archived forecast errors."""

import pandas as pd
import numpy as np

annual = pd.read_csv("annual_counts.csv")
monthly = pd.read_csv("national_monthly.csv")
assert len(monthly) == 1722 and len(annual) == 140
assert not monthly.duplicated(["year", "month", "disease"]).any()
assert not annual.duplicated(["year", "disease"]).any()
ratios, profiles, half = [], [], []
for disease, frame in annual.groupby("disease", sort=False):
    months = monthly[monthly.disease == disease].pivot(
        index="year", columns="month", values="notifications"
    )
    counts = frame.set_index("year")[["annual_count", "monthly_sum"]].sort_index()
    np.testing.assert_array_equal(months.loc[2006:2025].sum(axis=1), counts.monthly_sum)
    for first in [2014, 2015, 2017]:
        for last in [2025, 2024]:
            result = counts.loc[2023:last].mean() / counts.loc[first:2019].mean()
            ratios.append([disease, first, last, *result])
    totals = months.loc[2025:2026, 1:6].sum(axis=1)
    half.append([disease, *totals, 100 * (totals[2026] / totals[2025] - 1)])
    shares = months.div(months.sum(axis=1), axis=0)
    ref = shares.loc[2014:2019].mean()
    for years in [
        [2023],
        [2024],
        [2025],
        [2023, 2024, 2025],
        [2024, 2025],
        [2023, 2025],
        [2023, 2024],
    ]:
        p = shares.loc[years].mean()
        profiles.append(
            [
                disease,
                "+".join(map(str, years)),
                p.idxmax(),
                100 * p.loc[4:6].sum(),
                100 * p.loc[7:9].sum(),
                (p - ref).abs().sum() / 2,
            ]
        )


def export(name, data, cols):
    pd.DataFrame(data, columns=cols.split()).to_csv(name + ".csv", index=False)


export(
    "annual_ratios",
    ratios,
    "disease baseline_start recent_end annual_source monthly_sum",
)
export(
    "monthly_profiles", profiles, "disease included_years peak_month Q2_pct Q3_pct TVD"
)
export("first_half", half, "disease Jan_Jun_2025 Jan_Jun_2026 change_pct")
forecast = pd.read_csv("archived_forecast_predictions.csv")
forecast["error"] = (forecast.predicted - forecast.observed).abs()
totals = forecast.groupby(["disease", "model", "horizon", "test_period"], sort=False)[
    ["error", "observed"]
].sum()
totals["WAPE"] = totals.error / totals.observed
totals.to_csv("forecast_errors.csv")
