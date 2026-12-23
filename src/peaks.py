import numpy as np, pandas as pd

from scipy.signal import find_peaks

types = ["H1", "H3", "B", "residual"]


def total(g):
    t = g[types + ["positive", "tested"]].sum()
    d = dict(t)
    d["n"] = len(g)
    d["pct_positive"] = 100 * t.positive / t.tested
    for k in types:
        d[k + "_pct"] = 100 * t[k] / t.positive if t.positive else np.nan
    d["lead"] = t[types].idxmax() if t.positive else ""
    return d


def build(a, window, thr, prom, months, layout, drop, valid, day=3, *, mondays=None):
    """Assign ISO weeks by days after Monday (3 = Thursday, 0 = Monday)."""
    x = a.reset_index(drop=True).copy()
    if mondays is None:
        monday = pd.to_datetime(x.week.astype(str) + "1", format="%G%V%u")
    else:
        monday = pd.to_datetime(x.week.map(mondays))
    assigned = monday + pd.Timedelta(days=day)
    x["month"] = assigned.dt.month
    x["year"] = assigned.dt.year
    x["block"] = x.year - (x.month < layout).astype(int)
    if drop:
        x.loc[x.week.isin(drop), ["tested", "positive"] + types] = np.nan
    x["rate"] = 100 * x.positive / x.tested
    r = (
        x[["positive", "tested"]]
        .rolling(
            window, center=True, min_periods=window if not drop else window // 2 + 1
        )
        .sum()
    )
    x["smooth"] = 100 * r.positive / r.tested
    x.loc[x.positive.isna(), "smooth"] = np.nan
    curve = x.smooth.interpolate(limit_area="inside").fillna(0)
    peaks, prop = find_peaks(curve, height=thr, prominence=prom)
    x["prom"] = np.nan
    x.loc[peaks, "prom"] = prop["prominences"]
    x["peak"] = (
        x.prom.notna()
        & x.smooth.notna()
        & (x.index >= window // 2 + 1)
        & (x.index < len(x) - window // 2 - 1)
    )
    results = []
    for y, g in x.groupby("block"):
        if y < 2010 or y > 2025:
            continue
        q = g.dropna(subset=["positive"])
        d = total(q)
        d.update(
            season=y,
            region=x.region.iloc[0],
            calendar_start=layout,
            drop=valid,
            window=window,
            threshold=thr,
            prom_min=prom,
            summer_months="-".join(map(str, months)),
            expected=len(g),
        )
        for col in ["positive", "rate", "smooth", "tested"]:
            i = q[col].idxmax()
            d[col + "_wk"] = x.loc[i, "week"]
            d[col + "_max"] = x.loc[i, col]
            if col == "smooth":
                z = x.loc[i - window // 2 : i + window // 2].dropna(subset=["positive"])
                d["peak_lead"] = total(z)["lead"]
                for k in types:
                    d["peak_" + k] = z[k].sum()
        su = g[g.peak & g.month.isin(months)]
        wi = g[g.peak & g.month.isin([11, 12, 1, 2, 3])]
        for tag, h in [("summer", su), ("winter", wi)]:
            d[tag + "_candidates"] = "|".join(map(str, h.week))
            if len(h):
                k = h.smooth.idxmax()
                d[tag + "_wk"] = x.loc[k, "week"]
                d[tag + "_rate"] = x.loc[k, "smooth"]
        pairs = []
        for i in su.index:
            for j in wi.index:
                if abs(i - j) < 8:
                    continue
                val = curve.loc[min(i, j) : max(i, j)].min()
                if val <= 0.5 * min(curve[i], curve[j]):
                    pairs.append((curve[i] + curve[j], i, j, val))
        d["dual"] = int(bool(pairs)) if len(g) >= 50 else np.nan
        if pairs:
            _, i, j, val = max(pairs)
            d["valley"] = val
            d["separation"] = abs(i - j)
            for k, tag in [(i, "summer"), (j, "winter")]:
                d["pair_" + tag] = x.loc[k, "week"]
                d["pair_" + tag + "_rate"] = curve[k]
                d["pair_" + tag + "_lead"] = total(
                    x.loc[k - window // 2 : k + window // 2].dropna(subset=["positive"])
                )["lead"]
        results.append(d)
    return results, x


base = (3, 10, 5, [5, 6, 7, 8, 9], 7)


def main():
    p = pd.read_csv("panel.csv").set_index("week_id")
    w = pd.concat(
        [
            pd.read_csv("extend.csv").query("season<2010 or season>=2026"),
            pd.read_csv("regional.csv"),
        ],
        ignore_index=True,
    ).sort_values("week")
    allrows = []
    gaps = []
    for name, layout, day, n, th, pr, summer in [
        (k, l, j, 3, 10, 5, [5, 6, 7, 8, 9])
        for k, l, j in [
            ("base", 7, 3),
            ("Monday", 7, 0),
            ("Jan", 1, 3),
            ("Apr", 4, 3),
            ("May", 5, 3),
            ("Jun", 6, 3),
            ("Aug", 8, 3),
            ("Oct", 10, 3),
            ("drop28", 7, 3),
            ("drop34", 7, 3),
        ]
    ] + [
        (k, 7, 3, n, t, h, m)
        for k, n, t, h, m in [
            ("narrow", 3, 10, 5, [6, 7, 8]),
            ("high", 3, 15, 5, base[3]),
            ("low", 3, 5, 3, base[3]),
            ("smooth5", 5, 10, 5, base[3]),
        ]
    ]:
        drop = (
            list(w.loc[w.flag28 if name == "drop28" else w.weekflag, "week"].unique())
            if name.startswith("drop")
            else []
        )
        for r, a in w.groupby("region"):
            assert (pd.to_datetime(a.week.map(p.Monday)).diff().dropna().dt.days == 7).all()
            data, x = build(a, n, th, pr, summer, layout, drop, name, day=day, mondays=p.Monday)
            for d in data:
                z = x[x.block == d["season"]]
                for col in ["smooth", "positive"]:
                    d[col + "_ties"] = "|".join(map(str, z[z[col] == z[col].max()].week))
                d["winter_max"] = (
                    z[z.month.isin([11, 12, 1, 2, 3])].nlargest(1, "smooth").week.iloc[0]
                )
                d["start"] = z.week.min()
                d["end"] = z.week.max()
            allrows += data
    z = pd.DataFrame(allrows).rename(columns={"drop": "case"})
    assert len(z) == 14 * 32
    z.to_csv("grid17.csv", index=False)
    a = z.query('region=="South"').set_index(["case", "season"])
    b = z.query('region=="North"').set_index(["case", "season"])
    q = pd.DataFrame(index=a.index)
    for k in ["positive_wk", "smooth_wk", "winter_max", "pair_summer", "pair_winter"]:
        for j, t in [("S", a), ("N", b)]:
            q[j + k] = t[k]
        q["lag_" + k] = (
            pd.to_datetime(a[k].map(p.Monday)) - pd.to_datetime(b[k].map(p.Monday))
        ).dt.days / 7
    for j, t in [("S", a), ("N", b)]:
        q[j + "dual"] = t.dual
    q.to_csv("lags17.csv")
    print(q.loc["base"].iloc[:, 3:9].to_string())
    out = []
    for key, s in q.groupby(level=0, sort=False):
        o = [key, s.Sdual.sum(), s.Ndual.sum()]
        for c in ["lag_positive_wk", "lag_smooth_wk", "lag_winter_max"]:
            v = s[c]
            o += [
                v.median(),
                v.abs().median(),
                (v > 0).sum(),
                (v == 0).sum(),
                (v.abs() <= 2).sum(),
            ]
        out.append(o)
    f = pd.DataFrame(
        out,
        columns=["case", "South", "North"]
        + [
            k + "_" + v
            for k in ["count", "rate", "winter"]
            for v in ["median", "absmedian", "north_first", "same", "within2"]
        ],
    )
    f.to_csv("peak_summary.csv", index=False)
    print(f.iloc[:, [0, 1, 2, 8, 12, 13, 17]].to_string(index=False))
    print(
        z.query('case=="base" and dual==1')
        .groupby(["pair_summer_lead", "pair_winter_lead"])
        .size()
    )
    for label, cut in [("frozen", 202636), ("endJune", 202626)]:
        audit = []
        for region, g in w[w.week <= cut].groupby("region"):
            d, _ = build(g, *base, [], label, day=3, mondays=p.Monday)
            audit += d
        u = pd.DataFrame(audit)
        u.to_csv(label + ".csv", index=False)
        print(
            label,
            u.groupby("region").dual.sum(),
            (u.smooth_wk.values != z.query('case=="base"').smooth_wk.values).sum(),
        )


if __name__ == "__main__":
    main()
