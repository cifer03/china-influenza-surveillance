import pandas as p, numpy as np

a = p.read_csv("panel.csv")
q = a[a.week_id <= 202636]
v = []
for lo, hi in [
    (200601, 200953),
    (201001, 201553),
    (201601, 201853),
    (201901, 202053),
    (202101, 202253),
    (202301, 202553),
    (202601, 202636),
]:
    g = q[q.week_id.between(lo, hi)]
    v.append(
        [
            lo,
            hi,
            len(g),
            g.Sep_INF_ALL.count(),
            g.INF_ALL.count(),
            g.SPEC_PROCESSED_NB.count(),
            g.Total_positive.count(),
            g.Total_tested.count(),
        ]
    )
p.DataFrame(
    v,
    columns="start end calendar original_positive current_positive processed cnic_positive cnic_tested".split(),
).to_csv("coverage17.csv", index=False)
m = p.read_csv("month16.csv")
f = p.read_csv("season16.csv")
l = []
for rule, t in f.groupby("rule"):
    for omit in [None, 2014, 2015, 2016, 2017, 2018, 2023, 2024, 2025]:
        g = t[t.season != omit]
        cols = [
            "notifications",
            "Sep_INF_ALL",
            "Sep_SPEC_PROCESSED_NB",
            "Total_positive",
            "Total_tested",
            "graph",
        ]
        l.append(
            [
                rule,
                omit,
                *(
                    g[g.season >= 2023][cols].mean()
                    / g[g.season.between(2014, 2018)][cols].mean()
                ),
            ]
        )
v = p.DataFrame(l, columns=["rule", "omit"] + cols)
v.to_csv("leavegrowth.csv", index=False)
print(v.iloc[:9].round(2).to_string(index=False))
g = p.read_csv("grid17.csv")
print(
    g.query('case=="Oct" and season==2025')[
        [
            "start",
            "end",
            "pair_summer",
            "pair_summer_lead",
            "pair_summer_rate",
            "pair_winter_rate",
        ]
    ].to_string(index=False)
)
z = g.query("case=='base'")
z.to_csv("seasonal_peaks.csv", index=False)
print(
    g.query("case=='base' and dual==1")[
        ["region", "season", "pair_summer_rate", "pair_winter_rate"]
    ].round(2)
)
