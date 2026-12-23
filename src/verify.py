"""Regression checks for the frozen release. Run after rebuilding all tables."""

import pandas as pd
import numpy as np
from boot import fit, harmonic


def read(name):
    return pd.read_csv(name + ".csv")


samples = read("month16")
recent = samples.query("season>=2023")
cols = [
    "notifications",
    "Sep_INF_ALL",
    "Sep_SPEC_PROCESSED_NB",
    "Total_positive",
    "Total_tested",
    "graph",
]
for (rule, year), season in recent.groupby(["rule", "season"]):
    peaks = season.set_index("month")[cols[:2] + ["Total_positive"]].idxmax()
    assert set(peaks) == {
        dict(enumerate(["2023-12", "2025-01", "2025-12"], 2023))[year]
    }
summary = []
for rule, frame in samples.groupby("rule", sort=False):
    for season, part in frame.groupby("season"):
        if season in (2014, 2015, 2016, 2017, 2018, 2023, 2024, 2025):
            assert len(part) == 12 and part[cols].notna().all().all()
            summary.append(
                [
                    rule,
                    season,
                    part.notifications.corr(part.Sep_INF_ALL, method="spearman"),
                ]
            )
pd.DataFrame(summary, columns=["rule", "season", "spearman"]).to_csv(
    "seasonal_ranks.csv", index=False
)
history = []
for rule, frame in samples.groupby("rule", sort=False):
    frame = frame.set_index("month")
    for start, length in [(2014, 60), (2014, 36), (2015, 36), (2016, 36), (2023, 36)]:
        v = frame.loc[str(start) + "-07" :].iloc[:length]
        history.append(
            [rule, start, length, fit(harmonic(length), np.log1p(v[cols[:2]].values))]
        )
pd.DataFrame(history, columns=["rule", "start_july", "months", "r"]).to_csv(
    "historical_r.csv", index=False
)
ratio = read("ratio30")
assert len(ratio) == 30
assert (ratio.notifications > ratio[cols[1:5]].max(axis=1)).all()
np.testing.assert_allclose(
    ratio.iloc[0][cols].astype(float),
    [16.32, 2.69, 3, 2.42, 2.63, 1.74],
    atol=0.005,
    rtol=0,
)
windows = read("windows17")
assert (
    len(windows) == 8 and (windows.notifications > windows[cols[1:5]].max(axis=1)).all()
)
np.testing.assert_allclose(
    read("bootstrap17").r.iloc[:3], [0.892, 0.904, 0.895], atol=0.0005, rtol=0
)
seasons = read("season16").query("rule=='周四归月' and season>=2023")
np.testing.assert_allclose(
    100 * seasons.Total_positive / seasons.Total_tested,
    [17.29, 10.83, 15.49],
    atol=0.005,
    rtol=0,
)
lags = read("lags17").query("case=='base'")
assert len(lags) == 16 and lags.Sdual.sum() == 6 and lags.Ndual.sum() == 3
assert list(lags.query("season>=2023").lag_smooth_wk) == [2, 2, 2]
for _, d in read("annual_ratios").groupby(["baseline_start", "recent_end"]):
    for name in ["annual_source", "monthly_sum"]:
        assert set(d.loc[d[name] > 1, "disease"]) == {"流行性感冒", "百日咳"}
print(
    "PASS: peaks, count ratios, positivity, residual correlations, regional timing and annual comparisons"
)
