import numpy as np, pandas as pd


def harmonic(n):
    t = np.arange(n)
    return np.column_stack(
        [
            np.ones(n),
            t / 12,
            np.sin(2 * np.pi * t / 12),
            np.cos(2 * np.pi * t / 12),
            np.sin(4 * np.pi * t / 12),
            np.cos(4 * np.pi * t / 12),
        ]
    )


def fit(d, y):
    e = (np.eye(len(y)) - d @ np.linalg.pinv(d)) @ y
    return np.corrcoef(e.T)[0, 1]


if __name__ == "__main__":
    m = pd.read_csv("month16.csv")
    rng = np.random.default_rng(20260916)
    out = []
    loo = []
    for rule, h in m.query("season>=2023").groupby("rule", sort=False):
        assert len(h) == 36
        t = np.arange(36)
        base = harmonic(36)
        for model in [
            "trend_harmonics",
            "trend_harmonics_volume",
            "trend_month_indicators",
        ]:
            draws = {
                b: (
                    (rng.integers(0, 36, (4000, 36 // b, 1)) + np.arange(b)) % 36
                ).reshape(4000, 36)
                for b in [3, 6]
            }
            for src, vol in [
                ("Sep_INF_ALL", "Sep_SPEC_PROCESSED_NB"),
                ("Total_positive", "Total_tested"),
                ("graph", None),
            ]:
                if model.endswith("volume") and vol is None:
                    continue
                D = (
                    base
                    if model == "trend_harmonics"
                    else (
                        np.column_stack([base, np.log1p(h[vol])])
                        if model.endswith("volume")
                        else np.column_stack(
                            [
                                np.ones(36),
                                t / 12,
                                *[(t % 12 == j).astype(float) for j in range(1, 12)],
                            ]
                        )
                    )
                )
                Y = np.log1p(h[["notifications", src]].values)
                M = np.eye(36) - D @ np.linalg.pinv(D)
                e = M @ Y
                row = [rule, model, src, np.corrcoef(e.T)[0, 1]]
                for b, idx in draws.items():
                    z = M @ e[idx]
                    z -= z.mean(axis=1, keepdims=True)
                    v = (z[:, :, 0] * z[:, :, 1]).sum(1) / np.sqrt(
                        (z * z).sum(1).prod(1)
                    )
                    assert np.isfinite(v).all()
                    row += list(np.quantile(v, [0.025, 0.975]))
                out.append(row)
                if model == "trend_harmonics":
                    for omit in [2023, 2024, 2025]:
                        k = h.season.values != omit
                        loo.append([rule, src, omit, fit(base[k], Y[k])])
    o = pd.DataFrame(out, columns="rule model source r lo3 hi3 lo6 hi6".split())
    o.to_csv("bootstrap17.csv", index=False)
    l = pd.DataFrame(loo, columns="rule source omitted r".split())
    l.to_csv("omit17.csv", index=False)
    assert np.allclose(
        o.query('source=="Sep_INF_ALL"').iloc[:, 3:],
        pd.read_csv("influenza_bootstrap.csv").iloc[:, 3:],
        rtol=0,
        atol=1e-12,
    )
    print(o.iloc[:8].round(4).to_string(index=False))
    print(l.pivot(index=["rule", "source"], columns="omitted", values="r").round(4))
