from pathlib import Path
import os, numpy as np, pandas as pd, matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle, Patch
from matplotlib.lines import Line2D
from matplotlib.colors import LinearSegmentedColormap

out = Path("figures")
out.mkdir(exist_ok=True)
book = PdfPages("OneHealth_Figures_v27.pdf")
ink = "#172f43"
sl = "#496175"
red = "#ba442b"
blue = "#384f94"
green = "#00776b"
grid = "#dae3e9"
pale = "#e9f2f9"
sand = "#fff0de"
gold = "#d58518"
plt.rcParams.update(
    {
        "font.size": 8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.edgecolor": sl,
        "axes.labelcolor": ink,
        "text.color": ink,
        "xtick.color": sl,
        "ytick.color": sl,
        "ytick.major.size": 0,
        "xtick.major.size": 2,
        "axes.titleweight": "bold",
        "axes.titlesize": 9,
        "legend.frameon": False,
        "legend.fontsize": 7.6,
        "pdf.fonttype": 42,
        "svg.fonttype": "none",
    }
)


def fig(n, title, h=6):
    global f, key
    key = "Fig" + n
    f = plt.figure(figsize=(7.48, h))
    f.text(0.035, 1 - 0.22 / h, n, color=green, weight="bold", size=12)
    f.text(0.115, 1 - 0.22 / h, title, weight="bold", size=11.4)
    f.add_artist(
        Line2D(
            [0.035, 0.97],
            [1 - 0.31 / h] * 2,
            transform=f.transFigure,
            color=grid,
            lw=0.8,
        )
    )


def save(note):
    f.text(
        0.035, 0.095 / f.get_figheight(), note, fontsize=7.3, color=sl, linespacing=1.35
    )
    f.savefig(out / (key + ".pdf"))
    f.savefig(out / (key + ".png"), dpi=350)
    book.savefig(f)
    plt.close(f)


def ax(rect, title="", gy=True):
    a = f.add_axes(rect)
    a.set_title(title, loc="left", pad=7)
    a.set_axisbelow(True)
    if gy:
        a.grid(axis="y", color=grid, lw=0.48)
    return a


def legend(names, cols, y=0.9, styles=None):
    f.legend(
        [
            Line2D([], [], lw=1.7, color=c, ls=styles[i] if styles else "-")
            for i, c in enumerate(cols)
        ],
        names,
        ncol=len(names),
        loc="center",
        bbox_to_anchor=(0.5, y),
        columnspacing=1.7,
    )


def rd(n):
    return pd.read_csv("data/" + n + ".csv")


m = rd("month16").query("rule=='周四归月' and month>='2014-01'").reset_index(drop=True)
s = rd("season16").query("rule=='周四归月'").set_index("season")
l = rd("lags17").query("case=='base'")
r = rd("ratio30")
g = rd("regional")
N, F, C, P, T = (
    "notifications Sep_INF_ALL Total_positive Sep_SPEC_PROCESSED_NB Total_tested".split()
)
keys = [N, F, P, C, T]
cols = [red, blue, blue, green, green]
labels = [
    "Notifications",
    "FluNet positive",
    "FluNet processed",
    "CNIC positive",
    "CNIC tested",
]
short = lambda i: f"{i%100:02d}/{(i+1)%100:02d}"
seas = [str(i) + "/" + str(i + 1)[-2:] for i in range(2023, 2026)]
z = s.tail(3)
assert (
    len(m) == 150
    and len(l) == 16
    and s.loc[2018, C] == 55419
    and s.loc[2018, T] == 315462
)
fig("1", "National influenza surveillance in China, January 2014 to June 2026", 6.3)
legend(
    ["Notifications", "WHO FluNet", "CNIC weekly tables"],
    [red, blue, green],
    0.909,
    ["-", "-", "--"],
)
peaks = [m[m.season == yr][N].idxmax() for yr in z.index]
for i, (title, fields, colors, k) in enumerate(
    [
        ("A   Reported cases   (millions)", [N], [red], 1e6),
        ("B   Positive specimens   (thousands)", [F, C], [blue, green], 1000),
        (
            "C   Specimen volume   (thousands, FluNet processed and CNIC tested)",
            [P, T],
            [blue, green],
            1000,
        ),
    ]
):
    a = ax([0.085, 0.676 - i * 0.278, 0.875, 0.185], title)
    for j, col in enumerate(fields):
        a.plot(m.index, m[col] / k, color=colors[j], lw=1.25, ls="--" if j else "-")
        for h in m.index[m[col].isna()]:
            a.axvspan(h - 0.5, h + 0.5, color="#c3ccd4", lw=0, zorder=-1)
    for h, b, c in [(5.5, 65.5, pale), (113.5, 149.5, sand)]:
        a.axvspan(h, b, color=c, zorder=-2)
    for h in peaks:
        a.axvline(h, lw=0.7, color=sl, ls=":", zorder=0)
    a.set(xlim=(-0.5, 149.5), ylim=(0, m[fields].max().max() / k * 1.21))
    a.set_xticks(
        np.arange(0, 150, 12), [str(y) for y in range(2014, 2027)] if i == 2 else []
    )
    if not i:
        a.text(35, 6.65, "Five reference seasons", ha="center", color=blue)
        for h in peaks:
            a.text(
                h, 7.05, pd.Timestamp(m.month[h]).strftime("%b %y"), size=7, ha="center"
            )
save(
    "Blue and orange shading mark the reference and recent seasons. Dotted lines mark the three shared national peak months.\nGrey shows incomplete FluNet months for the indicated field. CNIC counts remain visible. ISO weeks are assigned by Thursday."
)
fig("2", "Influenza counts by reference period and surveillance source", 6.9)
f.text(
    0.04,
    0.896,
    "A   Recent mean relative to each historical mean",
    weight="bold",
    size=9.5,
)
for i, (tag, row) in enumerate(
    zip(["2014/15–2018/19", "2016/17–2018/19", "2018/19 only"], [0, 5, 10])
):
    a = ax([0.216 + i * 0.257, 0.65, 0.229, 0.19], "", False)
    a.set(xlim=(0, 21), ylim=(-0.55, 4.55), yticks=[], xticks=[1, 5, 10, 15])
    a.axvline(1, ls=":", color=sl, lw=0.8)
    a.text(0.5, 1.07, tag, ha="center", transform=a.transAxes, weight="bold", size=8.2)
    for j, k in enumerate(keys):
        val = r.loc[row, k]
        c = cols[j]
        v = 4 - j
        if i == 0:
            a.text(
                -0.045,
                v,
                labels[j],
                transform=a.get_yaxis_transform(),
                ha="right",
                va="center",
                size=8,
                color=c,
            )
        a.hlines(v, 1, val, color=c, lw=1.35)
        a.plot(
            val, v, marker="Dssoo"[j], ms=4.5, mfc="white" if j in [2, 4] else c, mec=c
        )
        a.text(
            val + 0.83,
            v,
            f"{val:.2f}",
            va="center",
            color=c,
            weight="bold" if j == 0 else "normal",
            size=7.5,
        )
for i, (name, series) in enumerate(
    [
        ("Notifications", [0]),
        ("Positive specimens", [1, 3]),
        ("Specimen volume", [2, 4]),
    ]
):
    a = ax([0.065 + i * 0.322, 0.362, 0.26, 0.181], chr(66 + i) + "   " + name)
    a.set(
        ylim=(0, 12) if not i else (0.75, 2.25),
        xlim=(-0.19, 5.38),
        yticks=[0, 3, 6, 9, 12] if not i else [1, 1.5, 2],
    )
    a.axhline(1, color=sl, ls=":", lw=0.85)
    a.set_xticks(range(5), [short(y) for y in range(2014, 2019)], size=7)
    for j in series:
        b = s.loc[2014:2018, keys[j]]
        b = b / b.iloc[0]
        c = cols[j]
        a.plot(
            range(5),
            b,
            color=c,
            lw=1.4,
            ls="--" if j in [2, 4] else "-",
            marker="Dssoo"[j],
            ms=4.4 if j in [1, 2] else 3.6,
            mfc="white" if j in [2, 4] else c,
            mec=c,
        )
        a.text(
            4.21,
            b.iloc[-1],
            f"{b.iloc[-1]:.2f}",
            color=c,
            weight="bold",
            va="center",
            size=7.6,
        )
    if i == 0:
        for j in [1, 2, 3]:
            a.text(
                j - (0.42 if j == 3 else 0),
                b.iloc[j] + 0.94,
                f"{b.iloc[j]:.2f}",
                ha="center",
                size=7.2,
                color=c,
            )
a = ax(
    [0.065, 0.115, 0.904, 0.14],
    "E   CNIC positive counts in later charts relative to weekly tables",
)
a.axvspan(12.5, 15.5, color=sand)
a.axhline(1, ls=":", color=sl, lw=0.75)
a.plot(range(16), s.graph_over_first, color=green, marker="o", ms=3.6)
a.set(xlim=(-0.45, 15.5), ylim=(0.88, 2.65), yticks=[1, 1.5, 2, 2.5])
a.set_xticks(range(16), [short(y) for y in range(2010, 2026)], size=7.2)
a.text(14, 2.13, "Recent seasons", ha="center", size=7.6)
for j in [13, 14, 15]:
    a.text(
        j,
        s.graph_over_first.iloc[j] + 0.18,
        f"{s.graph_over_first.iloc[j]:.2f}",
        ha="center",
        color=green,
        size=7.3,
    )
save(
    "A compares mean seasonal counts for 2023/24–2025/26 with each historical mean. B–D show ratios relative to 2014/15.\nB has a wider vertical scale than C and D. E uses seasonal estimates read from later CNIC charts divided by the sum of weekly\ncounts for the same season. Chart readings are approximate. Dotted lines mark a ratio of 1."
)
fig("3", "Which season ranked highest by each surveillance measure?", 6.45)
a1 = [
    "A   Influenza notifications",
    "B   Positive specimens",
    "C   Specimen volume",
    "D   CNIC pooled positivity",
]
for i, (fields, cs, unit, scale, cap) in enumerate(
    [
        ([N], [red], "Million cases", 1e6, 20),
        ([F, C], [blue, green], "Thousands", 1000, 300),
        ([P, T], [blue, green], "Thousands", 1000, 1900),
        (["pct"], [green], "Positive (%)", 1, 21),
    ]
):
    a = ax([0.106 + (i % 2) * 0.491, 0.603 - (i // 2) * 0.403, 0.36, 0.25], a1[i])
    for j, k in enumerate(fields):
        v = np.array(z[C] / z[T] * 100 if k == "pct" else z[k] / scale)
        xx = np.arange(3) + (j - 0.5) * 0.4 if len(fields) == 2 else np.arange(3)
        a.bar(xx, v, width=0.37 if len(fields) == 2 else 0.55, color=cs[j], alpha=0.84)
        for h, val in enumerate(v):
            lab = (
                f"{val:.2f}"
                if i in (0, 3)
                else f"{val:,.0f}" if i == 2 else f"{val:.1f}"
            )
            a.text(
                xx[h],
                val + 0.035 * cap,
                lab,
                ha="center",
                color=cs[j],
                fontsize=7.5,
                weight="bold" if val == max(v) else "normal",
            )
    a.set_xticks(range(3), seas)
    a.set(ylim=(0, cap), ylabel=unit, xlim=(-0.56, 2.56))
legend(["Notifications", "FluNet", "CNIC"], [red, blue, green], 0.909)


def change(k):
    return (
        format((z[k].iloc[-1] / z[k].iloc[0] - 1) * 100, "+.1f").replace("-", "−") + "%"
    )


pp = (z[C] / z[T] * 100).diff(2).iloc[-1]
for y, c, name, k, h, desc in [
    (0.121, blue, "FluNet", F, P, "Processed"),
    (0.088, green, "CNIC", C, T, "Tested"),
]:
    for x, lab in zip(
        [0.047, 0.177, 0.41, 0.643],
        [
            name,
            "Positive specimens " + change(k),
            desc + " " + change(h),
            (
                (
                    "Positivity "
                    + format(pp, "+.2f").replace("-", "−")
                    + " percentage points"
                )
                if k == C
                else ""
            ),
        ],
    ):
        f.text(x, y, lab, color=c, weight="bold", size=7.35)
save(
    "Bold bar labels mark each series maximum. Changes compare 2025/26 with 2023/24. CNIC positivity uses matched seasonal\ncounts. FluNet positive and processed specimens use different week definitions, so no positivity is calculated."
)
fig("4", "Regional influenza activity and differences in peak timing", 6.6)
u = m.tail(36).reset_index(drop=True)
for i, (k, title) in enumerate(
    [
        ("positive", "A   Positive specimens (thousands)"),
        ("tested", "B   Specimens tested (thousands)"),
        ("pct", "C   Monthly positivity (%)"),
    ]
):
    a = ax([0.077, 0.673 - 0.265 * i, 0.427, 0.172], title)
    for reg, c, mark in [("South", green, "o"), ("North", blue, "s")]:
        v = (
            100 * u[reg + "_positive"] / u[reg + "_tested"]
            if k == "pct"
            else u[reg + "_" + k] / 1000
        )
        a.plot(
            v, color=c, marker=mark, ms=2.5, lw=1.05, ls="-" if reg == "South" else "--"
        )
    a.set_xlim(-0.5, 35.5)
    a.set_ylim(bottom=0)
    a.set_xticks(
        range(0, 36, 6),
        (
            [pd.Timestamp(t).strftime("%b %y") for t in u.month.iloc[::6]]
            if i == 2
            else []
        ),
        size=7,
    )
    for h in [11.5, 23.5]:
        a.axvline(h, color=sl, ls=":", lw=0.7)
    a.axvspan(11.55, 12.5, color=sand, zorder=-2)
legend(["Southern China", "Northern China"], [green, blue], 0.91, ["-", "--"])
a = ax([0.635, 0.204, 0.213, 0.64], "", False)
a.set_title("D   Peak difference (weeks)", loc="left", x=-0.29, pad=7)
a.set(ylim=(15.6, -0.6), xlim=(-29, 29), xticks=[-25, 0, 25])
a.set_yticks(range(16), [short(y) for y in l.season])
a.axvline(0, color=sl, lw=0.7)
a.axhspan(12.5, 15.5, color=sand)
a.hlines(range(16), 0, l.lag_smooth_wk, color=sl)
a.scatter(l.lag_smooth_wk, range(16), s=18, c=ink)
for j, v in enumerate(l.lag_smooth_wk):
    a.text(
        v + (-2 if v < 0 else 2),
        j,
        f"{v:+.0f}" if v else "0",
        va="center",
        ha="right" if v < 0 else "left",
        size=7,
    )
a.set_xlabel("South minus north")
a.tick_params(axis="y", pad=13)
b = ax([0.875, 0.204, 0.093, 0.64], "", False)
b.axis("off")
b.set(xlim=(-0.5, 1.5), ylim=(15.6, -0.6))
for j, c in enumerate([green, blue]):
    b.text(j, -0.95, "SN"[j], ha="center", color=c, weight="bold")
    b.scatter(
        [j] * 16,
        range(16),
        marker="s",
        s=48,
        color=[c if x else "#e5eaf0" for x in l[["Sdual", "Ndual"][j]]],
    )
    b.text(
        j,
        16.55,
        str(int(l[["Sdual", "Ndual"][j]].sum())),
        ha="center",
        color=c,
        weight="bold",
    )
f.text(
    0.035,
    0.098,
    "July 2024 (shaded)     South   2,257 / 23,633  (9.55%)       North   87 / 8,105  (1.07%)",
    weight="bold",
    size=8.1,
)
save(
    "D compares peak weeks of three-week pooled positivity (south minus north). In 2012/13, the southern summer peak preceded\nthe northern winter peak by 25 weeks. In 2021/22 it followed by 25 weeks. These differences do not measure transmission time.\nColoured squares mark summer–winter pairs in the south (S) or north (N). Grey indicates no pair. Totals appear below."
)
fig("S1", "Data sources and scope of each comparison", 5.55)


def box(x, y, w, h, c, title, lines):
    f.add_artist(
        Rectangle(
            (x, y),
            w,
            h,
            facecolor="#f5f8fa",
            edgecolor="none",
            transform=f.transFigure,
            zorder=-1,
        )
    )
    f.add_artist(
        Rectangle((x, y + h - 0.007), w, 0.007, facecolor=c, transform=f.transFigure)
    )
    f.text(x + 0.014, y + h - 0.057, title, weight="bold", color=c, fontsize=9)
    f.text(x + 0.014, y + h - 0.09, lines, va="top", linespacing=1.52, size=8.1)


for j, (t, lines, c) in enumerate(
    [
        (
            "National notifications",
            "Jan 2006 to Jun 2026\n246 months per disease\nAnnual counts, 2006–2025",
            red,
        ),
        (
            "WHO FluNet · CHN",
            "2006 W01 to 2026 W36\n999 records over 1,079 weeks\nDetections and volume",
            blue,
        ),
        (
            "CNIC weekly reports",
            "2010 W01 to 2026 W36\n870 weeks, national and regional\nPositives and tests",
            green,
        ),
    ]
):
    box(0.035 + 0.315 * j, 0.66, 0.302, 0.235, c, t, lines)
f.text(0.036, 0.59, "Which sources enter each analysis?", weight="bold", size=10)
box(
    0.035,
    0.125,
    0.455,
    0.425,
    green,
    "A   Influenza only",
    "Notifications, FluNet and CNIC\nFive reference seasons, 2014/15–2018/19\nThree recent seasons, 2023/24–2025/26\n417 weeks assigned by Thursday\nPeak timing, count ratios and seasonal ranks\n\nCNIC regional extension, 2010/11–2025/26\nPeak differences and summer–winter pairs",
)
box(
    0.507,
    0.125,
    0.46,
    0.425,
    red,
    "B   Seven diseases, analysed separately",
    "National notifications only\nInfluenza, pertussis, scarlet fever, mumps,\nmeasles, rubella and pulmonary tuberculosis\n\nCalendar years 2023–2025 versus 2014–2019\nAnnual reports and monthly sums analysed\nseparately for each disease\nMonthly shares and January–June comparisons",
)
save(
    "The influenza comparison uses July–June seasons. Only CNIC supplied matched counts for pooled positivity.\nFluNet coverage refers to the original extract. Record counts include weeks with incomplete fields."
)
fig("S2", "Monthly influenza profiles and peak months", 5.75)
legend(
    ["Notifications", "FluNet positive", "CNIC positive"],
    [red, blue, green],
    0.898,
    ["-", "--", ":"],
)
a0 = []
for i, (yr, t) in enumerate(u.groupby("season")):
    a = ax([0.065 + i * 0.311, 0.559, 0.279, 0.249], seas[i])
    t = t.set_index("month")
    ids = [N, F, C, "South_positive", "North_positive"]
    a0.append([pd.Timestamp(t[k].idxmax()).strftime("%b %Y") for k in ids])
    h = t[N].argmax()
    a.axvspan(h - 0.47, h + 0.47, color=sand)
    for k, c, ls in zip(ids, [red, blue, green], ["-", "--", ":"]):
        a.plot(range(12), t[k] / t[k].max(), color=c, lw=1.55, ls=ls)
    a.set(ylim=(0, 1.06), yticks=[0, 0.5, 1])
    a.set_xticks([0, 3, 6, 9, 11], ["Jul", "Oct", "Jan", "Apr", "Jun"], size=7)
    a.text(
        0.99,
        1.105,
        "Spearman ρ = %.3f" % t[N].corr(t[F], method="spearman"),
        transform=a.transAxes,
        size=7.6,
        ha="right",
    )
f.text(0.045, 0.427, "Peak month by series", size=9.7, weight="bold")
a = ax([0.04, 0.106, 0.92, 0.285], "", False)
a.axis("off")
tab = a.table(
    cellText=[
        [name] + list(row)
        for name, row in zip(
            [
                "Notifications",
                "FluNet positive",
                "CNIC national",
                "CNIC south",
                "CNIC north",
            ],
            zip(*a0),
        )
    ],
    colLabels=["Series"] + seas,
    colWidths=[0.31, 0.23, 0.23, 0.23],
    cellLoc="center",
    bbox=[0, 0, 1, 1],
)
for (i, j), cell in tab.get_celld().items():
    cell.set_edgecolor("white")
    cell.set_facecolor(ink if not i else sand if (i, j) == (5, 3) else "#eef4f7")
    cell.get_text().set_color("white" if not i else ink)
save(
    "Each curve is divided by its own seasonal maximum. Shading marks the shared national peak month and the earlier northern peak.\nSpearman correlations compare monthly notifications and FluNet positives within each season (12 months)."
)
fig("S3", "Count ratios across all 38 sensitivity comparisons", 8.65)


def mat(d, y, h, title, labels0):
    a = ax([0.035, y, 0.93, h], title, False)
    a.axis("off")
    val = d[keys].values
    text = [
        [lab, "Thu" if row.rule == "周四归月" else "Mon"] + [f"{x:.2f}" for x in v]
        for lab, row, v in zip(labels0, d.itertuples(), val)
    ]
    tab = a.table(
        cellText=text,
        colLabels=[
            "Reference and recent window" if len(d) > 8 else "Start month",
            "Week",
            "Cases",
            "FluNet +",
            "Processed",
            "CNIC +",
            "Tested",
        ],
        cellLoc="center",
        colWidths=[0.344, 0.083, 0.097, 0.11, 0.135, 0.106, 0.125],
        bbox=[0, 0, 1, 1],
    )
    tab.auto_set_font_size(False)
    tab.set_fontsize(7.15)
    for (i, j), cell in tab.get_celld().items():
        cell.set_linewidth(0.35)
        cell.set_edgecolor("white")
        if j == 0:
            cell.get_text().set_ha("left")
        if i == 0:
            cell.set_facecolor(ink)
            cell.get_text().set_color("white")
        elif j < 2:
            cell.set_facecolor("#edf2f6" if (i - 1) // 2 % 2 == 0 else "#fafbfd")
        else:
            w = val[i - 1, j - 2]
            cell.set_facecolor(plt.cm.Blues(0.045 + 0.86 * np.log(w) / np.log(44)))
            cell.get_text().set_color("white" if w >= 10 else ink)


order = [j for i in range(15) for j in (i, i + 15)]
labs = [
    a + "   ·   " + b
    for a in ["14/15–18/19", "16/17–18/19", "18/19 only"]
    for b in ["All three", "Omit 23/24", "Omit 24/25", "Omit 25/26", "Add 22/23"]
    for _ in range(2)
]
mat(
    r.iloc[order],
    0.333,
    0.563,
    "A   Three references × five recent windows × two week assignments",
    labs,
)
w = rd("windows17").iloc[[j for i in range(4) for j in (i, i + 4)]]
mat(w, 0.095, 0.165, "B   Four start months × two week assignments", list(w.start))
save(
    "Darker cells indicate larger recent-to-reference mean ratios on a common log scale. + denotes positives. Processed refers to\nFluNet and tested to CNIC. In B, four reference years and three recent years shift together as specified in Table S6. The two\nCNIC columns in B are calculated from the frozen window data. Thu and Mon assign the ISO week to the indicated weekday."
)
fig("S4", "Influenza types, subtypes and B lineages by season", 7.65)
w = rd("WHO").set_index("ISOYW")
t = rd("panel").set_index("week_id")
w = w.loc[t[t.season.isin([2014, 2015, 2016, 2017, 2018, 2023, 2024, 2025])].index]
w["V"] = w.filter(regex="^BVIC").sum(axis=1)
w = w.groupby(t.season).sum(numeric_only=True)
v = w[["AH3", "AH1N12009", "V", "BYAM", "BNOTDETERMINED"]].copy()
v["Other"] = w.INF_ALL - v.sum(axis=1)
assert (v.Other >= 0).all() and (w.INF_ALL == s.loc[w.index, F]).all()


def heat(data, total, rect, title, left=True, full=False):
    a = ax(rect, title, False)
    q = data.div(total, axis=0) * 100
    a.imshow(
        q,
        cmap=LinearSegmentedColormap.from_list(
            "counts", ["#f2f6f8", "#89c6c6", "#005a61"]
        ),
        vmin=0,
        vmax=100,
        aspect="auto",
    )
    a.set_yticks(range(len(q)), [short(i) for i in q.index] if left else [], size=7.4)
    a.set_xticks(
        range(6), ["H3N2", "H1pdm", "B/Vic", "B/Yam", "B un.", "Other"], size=7.1
    )
    a.xaxis.tick_top()
    a.tick_params(length=0)
    for i, row in enumerate(q.values):
        for j, x in enumerate(row):
            label = (
                "†" if x < 0 else "0" if x == 0 else "<0.1" if x < 0.05 else f"{x:.1f}"
            )
            a.text(
                j,
                i,
                label,
                ha="center",
                va="center",
                size=7.1,
                color="white" if x > 68 else ink,
            )
    a.axhline(len(q) - 3.5, color=ink, lw=1)
    a.spines["bottom"].set_visible(False)


heat(
    v,
    w.INF_ALL,
    [0.165, 0.657, 0.678, 0.195],
    "A   WHO FluNet, China (% of detections)",
)
for j, reg in enumerate(["South", "North"]):
    b = g[g.region == reg].groupby("season").sum(numeric_only=True)
    heat(
        b[["H3", "H1", "V", "Y", "U", "residual"]],
        b.positive,
        [0.105 + j * 0.444, 0.144, 0.411, 0.39],
        ["B   CNIC, southern China (%)", "C   CNIC, northern China (%)"][j],
        not j,
    )
save(
    "H1pdm = A(H1N1)pdm09. B un. = B total minus assigned lineages. Other = positives minus H3N2, H1pdm and all B.\n† Southern China, 2021/22 (2021 W40). The English table lists 352 B vs 351 positives. Lineage entries sum to 351 (348 + 3).\n† Southern China, 2024/25 (2024 W30). H1pdm, H3N2 and B sum to 500 vs 498 positives. Both source totals are retained.\nNegative residuals are marked †. Shares use all positives. Lines separate the three recent seasons."
)
n = rd("national_monthly")
names = [
    "Influenza",
    "Pertussis",
    "Scarlet fever",
    "Mumps",
    "Measles",
    "Rubella",
    "Pulmonary tuberculosis",
]
fig("S5", "Monthly notifications by disease, January 2006 to June 2026", 7.4)
for j, (k, name) in enumerate(zip(n.disease.unique(), names)):
    a = ax(
        [0.057 + 0.317 * (j % 3), 0.658 - 0.273 * (j // 3), 0.257, 0.206], name, False
    )
    tab = n[n.disease == k].pivot(index="year", columns="month", values="notifications")
    im = a.imshow(
        np.log10(1 + tab), vmin=0, vmax=np.log10(1e7 + 1), cmap="YlGnBu", aspect="auto"
    )
    a.set_yticks([0, 4, 8, 12, 16, 20], [2006, 2010, 2014, 2018, 2022, 2026], size=7)
    a.set_xticks(range(12), list("JFMAMJJASOND"), size=7)
    a.tick_params(length=0)
    for y in [7.5, 13.5]:
        a.axhline(y, color="#f5894b", lw=1)
ca = f.add_axes([0.424, 0.193, 0.485, 0.021])
bar = f.colorbar(im, cax=ca, orientation="horizontal")
bar.set_ticks(
    np.log10(1 + np.array([0, 10, 100, 1000, 10000, 100000, 1000000, 10000000])),
    labels=["0", "10", "100", "1k", "10k", "100k", "1M", "10M"],
)
ca.set_title("Monthly cases", loc="left", pad=9)
save(
    "Darker colours indicate more cases on a common log₁₀(count + 1) scale. Orange lines bracket 2014–2019.\nWhite cells after June 2026 fall outside follow-up. Each row runs from January to December."
)
fig("S6", "Distribution of annual notifications across months", 6.8)
legend(
    ["2014–2019 mean", "2023", "2024", "2025"],
    [ink, blue, gold, green],
    0.906,
    ["-", "--", ":", "-."],
)
for j, (k, name) in enumerate(zip(n.disease.unique(), names)):
    a = ax([0.091 + 0.479 * (j % 2), 0.732 - 0.209 * (j // 2), 0.376, 0.107], name)
    d = n[n.disease == k].pivot(index="year", columns="month", values="notifications")
    d = 100 * d.div(d.sum(axis=1), axis=0)
    for h, c, ls in zip(
        [d.loc[2014:2019].mean(), *d.loc[2023:2025].values],
        [ink, blue, gold, green],
        ["-", "--", ":", "-."],
    ):
        a.plot(range(12), h, lw=1.45, color=c, ls=ls)
    a.set_xticks(range(12), list("JFMAMJJASOND"), size=7)
    a.set_ylim(bottom=0)
    a.set_ylabel("%", rotation=0, labelpad=7)
f.text(
    0.57,
    0.175,
    "Each disease has its own vertical scale.\nThe reference gives equal weight to each\ncalendar year from 2014 through 2019.",
    size=8.6,
    va="center",
    linespacing=1.6,
)
save(
    "Shares use the sum of monthly cases within each calendar year. The six-year mean is calculated after normalising each year."
)
book.close()
