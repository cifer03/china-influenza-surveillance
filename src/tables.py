import pandas as p, numpy as np
from boot import harmonic, fit

m = p.read_csv("month16.csv")
a = p.read_csv("window_config.csv").iloc[:, :4]
out = []
for rule, name, ref, now in a.values:
    d = m[m.rule == rule].set_index("month")
    b = d.loc[slice(*ref.split(" to "))]
    v = d.loc[slice(*now.split(" to "))]
    c = [
        "notifications",
        "Sep_INF_ALL",
        "Sep_SPEC_PROCESSED_NB",
        "Total_positive",
        "Total_tested",
        "graph",
    ]
    out.append(
        [
            rule,
            name,
            ref,
            now,
            *(v[c].mean() / b[c].mean()),
            *[
                fit(harmonic(len(v)), np.log1p(v[["notifications", k]].values))
                for k in ["Sep_INF_ALL", "Total_positive", "graph"]
            ],
        ]
    )
p.DataFrame(out, columns=[*a.columns, *c, "rWHO", "rCN", "rGraph"]).to_csv(
    "windows17.csv", index=False
)
