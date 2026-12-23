import pandas as p, numpy as np, ast

a = p.read_csv("panel.csv").set_index("week_id")
w = p.read_csv("paired.csv").set_index("week")
q = p.read_csv("read16.csv")
x = (
    p.read_csv("pixels.csv")
    .query("width==.14 and cutoff==38")
    .merge(q[["season", "release"]])
)
assert len(x) == 1670
x = p.concat([x, p.read_csv("edge.csv")], ignore_index=True)
cols = ["H1", "H3", "B"]
a = a.join(w[cols + ["F_" + c for c in cols]])
for r in ["South", "North"]:
    s = x[x.region == r].set_index("week")
    a[r + "_graph"] = s.height
    for c in cols:
        a[r + "_g" + c] = s[c]
    t = (
        p.concat([p.read_csv("regional.csv"), p.read_csv("boundary.csv")])
        .query("region==@r")
        .set_index("week")
    )
    for c in cols:
        a[r + "_" + c] = t[c]
a["graph"] = a.South_graph + a.North_graph
a["yr"] = a.index // 100
a["wk"] = a.index % 100
a["th"] = p.to_datetime(a.Monday) + p.Timedelta(days=3)
d = (
    p.read_csv("national_monthly.csv")
    .query("disease=='流行性感冒'")
    .set_index("date")
    .notifications
)
t = [
    "Total_tested",
    "North_tested",
    "South_tested",
    "SPEC_PROCESSED_NB",
    "Total_positive",
    "North_positive",
    "South_positive",
    "INF_ALL",
    "graph",
]
out = []
for y in range(2010, 2026):
    for n in [4, 8, 12]:
        for gap in [0, 1, 2]:
            u = a[(a.yr == y) & a.wk.between(40 - gap - n, 39 - gap)]
            v = a.loc[y * 100 + 41 :].iloc[gap : gap + n]
            row = dict(year=y, length=n, gap=gap)
            for k in t:
                l = u[k].sum(min_count=n)
                h = v[k].sum(min_count=n)
                row[k + "_before"] = l
                row[k + "_after"] = h
                row[k + "_ratio"] = h / l if l else np.nan
            for j in ["before", "after"]:
                row["volume_" + j] = (
                    row["SPEC_PROCESSED_NB_" + j] / row["Total_tested_" + j]
                )
            row["north_contribution"] = (
                row["North_tested_after"] - row["North_tested_before"]
            ) / (row["Total_tested_after"] - row["Total_tested_before"])
            row["relative"] = row["volume_after"] / row["volume_before"]
            out.append(row)
z = p.DataFrame(out)
z.to_csv("oct_windows.csv", index=False)
k = z.query("length==8 and gap==0")
print(
    k[
        [
            "year",
            "North_tested_ratio",
            "South_tested_ratio",
            "Total_tested_ratio",
            "SPEC_PROCESSED_NB_ratio",
            "relative",
        ]
    ]
    .round(2)
    .to_string(index=False)
)
print(k.query("year==2024").T)
a.loc[202425:202515, ["Monday"] + t + ["url"]].to_csv("oct_weeks.csv")
C = (
    t
    + ["South_graph", "North_graph", "Sep_INF_ALL", "Sep_SPEC_PROCESSED_NB"]
    + cols
    + ["F_" + c for c in cols]
    + [r + "_" + k + c for r in ["North", "South"] for c in cols for k in ["", "g"]]
)
data = []
nats = []
results = []
peak = []
corr = []
for rule, day in [("周四归月", 3), ("周一归月", 0)]:
    m = (p.to_datetime(a.Monday) + p.Timedelta(days=day)).dt.strftime("%Y-%m")
    b = a[C].groupby(m).agg(lambda v: v.sum(min_count=len(v)))
    b = b.loc["2010-07":"2026-06"].copy()
    b.index.name = "month"
    b["notifications"] = d
    b["season"] = b.index.str[:4].astype(int) - (b.index.str[5:].astype(int) < 7)
    b["rule"] = rule
    assert b.notifications.count() == 192
    data.append(b)
    total = b.groupby("season")[["notifications"] + C].sum(min_count=12)
    for r in ["North", "South"]:
        total[r + "_positivity"] = total[r + "_positive"] / total[r + "_tested"]
        total[r + "_leader"] = (
            total[[r + "_" + c for c in cols]]
            .dropna()
            .idxmax(axis=1)
            .str.split("_")
            .str[-1]
        )
        total[r + "_graphLeader"] = (
            total[[r + "_g" + c for c in cols]]
            .dropna()
            .idxmax(axis=1)
            .str.split("_g")
            .str[-1]
        )
    total["graph_minus_first"] = total.graph - total.Total_positive
    total["graph_over_first"] = total.graph / total.Total_positive
    total["rule"] = rule
    nats.append(total)
    for i in (
        p.read_csv("influenza_sensitivity_30.csv").query("rule==@rule").itertuples()
    ):
        ref = ast.literal_eval(i.reference_starts)
        now = ast.literal_eval(i.recent_starts)
        f = total.select_dtypes("number")
        v = f.loc[now].mean(skipna=False) / f.loc[ref].mean(skipna=False).replace(
            0, np.nan
        )
        orig = [
            i.notifications_ratio,
            i.positive_detections_ratio,
            i.processed_specimens_ratio,
        ]
        assert np.allclose(
            v[["notifications", "Sep_INF_ALL", "Sep_SPEC_PROCESSED_NB"]],
            orig,
            atol=1e-10,
            rtol=0,
        )
        results.append(dict(rule=rule, ref=str(ref), now=str(now), **v.to_dict()))
    for y, h in b.groupby("season"):
        row = dict(rule=rule, season=y)
        for c in ["notifications"] + C[:13]:
            row[c] = h[c].idxmax() if h[c].notna().all() else None
        peak.append(row)
    h = b[b.season >= 2023]
    time = np.arange(36)
    D = np.array(
        [
            np.ones(36),
            time / 12,
            *[g(j * 2 * np.pi * time / 12) for j in [1, 2] for g in [np.sin, np.cos]],
        ]
    ).T
    for c in [
        "Sep_INF_ALL",
        "INF_ALL",
        "Total_positive",
        "graph",
        "North_positive",
        "South_positive",
        "North_graph",
        "South_graph",
    ]:
        Y = np.log1p(h[["notifications", c]].values)
        e = Y - D @ np.linalg.pinv(D) @ Y
        corr.append([rule, c, np.corrcoef(e.T)[0, 1]])
p.concat(data).to_csv("month16.csv")
p.concat(nats).to_csv("season16.csv")
p.DataFrame(results).to_csv("ratio30.csv", index=False)
p.DataFrame(peak).to_csv("peak16.csv", index=False)
p.DataFrame(corr, columns=["rule", "source", "r"]).to_csv(
    "correlation.csv", index=False
)
