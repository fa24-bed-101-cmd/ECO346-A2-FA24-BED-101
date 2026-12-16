"""ECO346 Assignment 2 - FA24-BED-101 (focus: Greece). Run from the repository root."""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from statsmodels.tsa.filters.hp_filter import hpfilter

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
FOCUS, BASE_YEAR = "GRC", 2007   # 2007: Greece just before the debt crisis
SIX = ["GRC", "SAU", "SLV", "BGD", "NIC", "PAK"]
NAME = dict(zip(SIX, ["Greece", "Saudi Arabia", "El Salvador", "Bangladesh", "Nicaragua", "Pakistan"]))
COL = dict(zip(SIX, ["#0072B2", "#E69F00", "#009E73", "#CC79A7", "#D55E00", "#000000"]))
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})

def save(fig, name):
    fig.savefig(f"figures/{name}.svg", bbox_inches="tight")
    fig.savefig(f"/tmp/{name}.png", dpi=110, bbox_inches="tight")
    plt.close(fig)

def spread(values, gap):
    """Nudge label positions apart so they do not overlap."""
    out = {}
    last = -np.inf
    for k, v in sorted(values.items(), key=lambda kv: kv[1]):
        last = max(v, last + gap); out[k] = last
    return out

# ---------- cross-section ----------
IND = ["gdppc_ppp", "life_exp", "u5mr", "ter_gross", "internet", "lfp_female", "fertility", "urban"]
wdi = pd.read_csv(BASE + "wdi_multi.csv")
x = (wdi[wdi.year.between(2019, 2024)].sort_values("year")
     .groupby("iso3")[IND].last().dropna())
assert len(x) == 137, len(x)

# ---------- Q1 ----------
s = pd.DataFrame({
    "GDP per capita (log)": (np.log(x.gdppc_ppp) - np.log(100)) / (np.log(75000) - np.log(100)),
    "Life expectancy": (x.life_exp - 20) / 65,
    "Under-5 survival": (200 - x.u5mr) / 200,
    "Tertiary enrolment": x.ter_gross / 100,
    "Internet use": x.internet / 100,
    "Women's labour force": x.lfp_female / 100}).clip(0, 1)
idx = pd.DataFrame({"I1": s.iloc[:, :5].mean(axis=1),
                    "I2": s.iloc[:, :5].prod(axis=1) ** (1 / 5),
                    "I3": s.mean(axis=1)})
rank = idx.rank(ascending=False, method="min").astype(int)
print("Q1 ranks\n", rank.loc[SIX])
print("scores\n", s.loc[SIX].round(3))
for c in ["I2", "I3"]:
    d = (rank[c] - rank.I1).abs()
    print(f"I1->{c}: mean |change| six={d[SIX].mean():.2f}, all={d.mean():.2f}")

fig, ax = plt.subplots(figsize=(8, 6))
for k in SIX:
    ax.plot([0, 1, 2], rank.loc[k, ["I2", "I1", "I3"]], "-o", color=COL[k], lw=2)
for col, pos, ha, dx in [("I2", 0, "right", -.06), ("I3", 2, "left", .06)]:
    for k, y in spread(rank.loc[SIX, col].to_dict(), 4).items():
        ax.text(pos + dx, y, f"{NAME[k]} ({rank.loc[k, col]})", color=COL[k], ha=ha, va="center")
for k, ly in spread(rank.loc[SIX, "I1"].to_dict(), 4).items():
    ax.text(1.04, ly, str(rank.loc[k, "I1"]), color=COL[k], va="center", fontsize=8)
ax.set_xticks([0, 1, 2], ["I2\ngeometric, 5 scores", "I1\narithmetic, 5 scores", "I3\narithmetic, 6 scores"])
ax.set_xlim(-.7, 2.7); ax.invert_yaxis(); ax.set_ylabel("World rank out of 137 (1 = highest)")
ax.set_title("Figure 1. World ranks under three indices")
save(fig, "fig1_slopegraph")

# ---------- Q2 ----------
from scipy.cluster.hierarchy import linkage, leaves_list
from scipy.spatial.distance import squareform
y = x.assign(gdppc_ppp=np.log(x.gdppc_ppp))
corr = y.corr(method="spearman")
# cluster on 1 - |rho| so that strong negative links (fertility, u5mr) also count as moving together
dist = squareform((1 - corr.abs()).values, checks=False)
order = corr.index[leaves_list(linkage(dist, "average", optimal_ordering=True))]
c = corr.loc[order, order]
avg = (corr.abs().sum() - 1) / 7
print("Q2 mean |rho|\n", avg.sort_values().round(3)); print(corr.round(2).to_string())
fig, ax = plt.subplots(figsize=(7, 6))
im = ax.imshow(c, cmap="RdBu_r", vmin=-1, vmax=1)
for i in range(8):
    for j in range(8):
        ax.text(j, i, f"{c.iat[i, j]:.2f}", ha="center", va="center", fontsize=8,
                color="white" if abs(c.iat[i, j]) > .6 else "black")
ax.set_xticks(range(8), order, rotation=45, ha="right"); ax.set_yticks(range(8), order)
fig.colorbar(im, ax=ax, shrink=.8, label="Spearman correlation")
ax.set_title("Figure 2a. Rank correlations, 137 countries (GDP in logs)")
save(fig, "fig2a_heatmap")

fig, axes = plt.subplots(2, 3, figsize=(10, 6.5), sharex=True, sharey=True)
med = s.median()
for ax, k in zip(axes.flat, SIX):
    ax.barh(s.columns, s.loc[k], color=COL[k])
    ax.plot(med, s.columns, "D", color="grey", ms=4, label="Median of 137")
    ax.set_title(NAME[k]); ax.set_xlim(0, 1)
axes[0, 0].invert_yaxis(); axes[0, 0].legend(frameon=False, fontsize=7, loc="lower right")
fig.suptitle("Figure 2b. Goalpost scores (0-1), one panel per country")
fig.tight_layout(); save(fig, "fig2b_profiles")

# ---------- panel ----------
mpd = pd.read_csv(BASE + "mpd2023.csv")
w = mpd[mpd.year.between(1950, 2022)].pivot(index="year", columns="countrycode", values="gdppc")
w = w.dropna(axis=1).drop(columns=["RUS", "SUN", "CSK", "YUG"], errors="ignore")
assert w.shape == (73, 141), w.shape
lw = np.log(w)

# ---------- Q3 ----------
g = w[FOCUS]; lg = lw[FOCUS]
ma = lg.rolling(5, center=True).mean()
trend = hpfilter(lg, lamb=100)[1]
growth = 100 * (lg[2022] - lg[1950]) / 72
print(f"Q3 growth={growth:.2f}; 1950={g[1950]:.0f}, 2007={g[2007]:.0f}, 2022={g[2022]:.0f}, peak={g.idxmax()}")
print(pd.DataFrame({"log": lg, "ma": ma, "hp": trend}).loc[2015:].round(3))
fig, a = plt.subplots(2, 2, figsize=(10, 7))
a[0, 0].plot(g); a[0, 0].set_title("(a) Level, linear axis"); a[0, 0].set_ylabel("2011 international $")
a[0, 1].plot(g); a[0, 1].set_yscale("log"); a[0, 1].set_title("(b) Level, log axis")
ticks = [2500, 5000, 10000, 20000, 30000]
a[0, 1].set_yticks(ticks, [f"{t:,}" for t in ticks]); a[0, 1].minorticks_off()
a[1, 0].plot(g / g[BASE_YEAR] * 100); a[1, 0].axhline(100, color="grey", lw=.8, ls="--")
a[1, 0].set_title(f"(c) Index, {BASE_YEAR} = 100")
a[1, 1].plot(lg, color="grey", lw=1, label="log GDP per capita")
a[1, 1].plot(ma, label="5-year centred MA"); a[1, 1].plot(trend, label="HP trend (λ=100)")
a[1, 1].set_title("(d) Trend and cycle (natural log)"); a[1, 1].legend(frameon=False)
fig.suptitle("Figure 3. Greece: GDP per capita, 1950-2022"); fig.tight_layout()
save(fig, "fig3_greece")

# ---------- Q4 ----------
fig, ax = plt.subplots(figsize=(10, 6))
ax.plot(w.index, w.values, color="lightgrey", lw=.5)
for k in SIX:
    ax.plot(w[k], color=COL[k], lw=2)
for k, ly in spread({k: lw.loc[2022, k] for k in SIX}, .17).items():
    ax.text(2023, np.exp(ly), NAME[k], color=COL[k], va="center")
ax.set_yscale("log"); ax.set_xlim(1950, 2035); ax.set_ylabel("GDP per capita (log scale)")
ax.set_title("Figure 4a. Six countries among 141 trajectories")
save(fig, "fig4a_trajectories")

dbl = {}
for k in SIX:
    hit = w.index[w[k] >= 2 * w.loc[1950, k]]
    dbl[k] = int(hit[0]) if len(hit) else None
print("Q4 doubling", dbl)
fig, ax = plt.subplots(figsize=(10, 6)); ends = {}; last_t = {}
for k, d in dbl.items():
    if d is None: continue
    seg = w.loc[d - 10:d + 25, k] / w.loc[d, k] * 100
    ax.plot(seg.index - d, seg, color=COL[k], lw=2)
    ends[k] = seg.iloc[-1]; last_t[k] = seg.index[-1] - d
for k, ly in spread(ends, 9).items():
    ax.text(last_t[k] + .6, ly, f"{NAME[k]} (t=0: {dbl[k]})", color=COL[k], va="center")
ax.axvline(0, color="grey", ls="--", lw=.8); ax.axhline(100, color="grey", ls="--", lw=.8)
ax.set_xlim(-10, 38); ax.set_xlabel("Years from doubling year"); ax.set_ylabel("GDP per capita (t=0 is 100)")
ax.set_title("Figure 4b. Event time around the doubling of 1950 income")
save(fig, "fig4b_event_time")

sd6, sdall = lw[SIX].std(axis=1), lw.std(axis=1)   # sample SD (n-1)
print(f"Q4 SD six: 1950={sd6[1950]:.2f} 2022={sd6[2022]:.2f} (population: {lw.loc[1950,SIX].std(ddof=0):.2f}, {lw.loc[2022,SIX].std(ddof=0):.2f})")
print(f"SD all: 1950={sdall[1950]:.2f} 2022={sdall[2022]:.2f}")
print(sd6.iloc[::6].round(2).to_string()); print(sd6.idxmin(), sd6.min(), sd6.idxmax(), sd6.max())
print(w.loc[[1950, 2022], SIX].T)
fig, ax = plt.subplots(figsize=(9, 5))
ax.plot(sd6, lw=2, label="Six countries"); ax.plot(sdall, lw=2, color="grey", label="All 141 countries")
ax.set_ylabel("SD of log GDP per capita"); ax.legend(frameon=False)
ax.set_title("Figure 4c. Sigma convergence, 1950-2022")
save(fig, "fig4c_sigma")
