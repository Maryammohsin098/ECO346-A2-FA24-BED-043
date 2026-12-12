"""ECO346 Assignment 2 - FA24-BED-043
Run from the repository root:  python code/assignment2.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")                      # save figures without opening windows
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy.cluster.hierarchy import leaves_list, linkage
from scipy.spatial.distance import squareform

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
FOCUS = "NLD"
MINE = ["NLD", "GTM", "IDN", "PRT", "IND", "PAK"]
NAMES = {"NLD": "Netherlands", "GTM": "Guatemala", "IDN": "Indonesia",
         "PRT": "Portugal", "IND": "India", "PAK": "Pakistan"}
COL = dict(zip(MINE, ["#0072B2", "#E69F00", "#009E73", "#CC79A7", "#D55E00", "#000000"]))
BASE_YEAR = 1973                           # Figure 3c: change if you prefer, and explain why

FIG = Path(__file__).resolve().parents[1] / "figures"
FIG.mkdir(exist_ok=True)
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})

def save(fig, name):
    fig.savefig(FIG / f"{name}.svg", bbox_inches="tight")
    plt.close(fig)

def spread(values, gap):
    """Move label positions apart so that they do not overlap."""
    s = pd.Series(values).sort_values()
    for i in range(1, len(s)):
        s.iloc[i] = max(s.iloc[i], s.iloc[i - 1] + gap)
    return s.to_dict()

# ---------- Cross-section (Questions 1-2) ----------
IND = ["gdppc_ppp", "life_exp", "u5mr", "ter_gross", "internet",
       "lfp_female", "fertility", "urban"]
wdi = pd.read_csv(BASE + "wdi_multi.csv")
wdi = wdi[wdi["year"].between(2019, 2024)].sort_values(["iso3", "year"])
cross = wdi.groupby("iso3")[IND].last().dropna()   # last non-missing value of each indicator
print("Cross-section countries:", len(cross))
assert len(cross) == 137

# ---------- Question 1 ----------
def goalpost(x, lo, hi):
    return ((x - lo) / (hi - lo)).clip(0, 1)

sc = pd.DataFrame(index=cross.index)
sc["GDP (log)"] = goalpost(np.log(cross["gdppc_ppp"]), np.log(100), np.log(75000))
sc["Life exp."] = goalpost(cross["life_exp"], 20, 85)
sc["Child survival"] = goalpost(cross["u5mr"], 200, 0)     # min=200, max=0 reverses it
sc["Tertiary"] = goalpost(cross["ter_gross"], 0, 100)
sc["Internet"] = goalpost(cross["internet"], 0, 100)
sc["Women LFP"] = goalpost(cross["lfp_female"], 0, 100)

five = sc.iloc[:, :5]
index = pd.DataFrame({
    "I1": five.mean(axis=1),
    "I2": five.prod(axis=1) ** (1 / 5),
    "I3": sc.mean(axis=1),
})
ranks = index.rank(ascending=False, method="min").astype(int)

print("\nQ1 world ranks (1 = highest)\n", ranks.loc[MINE])
moves = pd.DataFrame({"I1_to_I2": (ranks.I2 - ranks.I1).abs(),
                      "I1_to_I3": (ranks.I3 - ranks.I1).abs()}).loc[MINE]
print("\nAbsolute rank changes\n", moves, "\nMean:\n", moves.mean().round(2))

fig, ax = plt.subplots(figsize=(8, 8))
left = spread({c: ranks.loc[c, "I1"] for c in MINE}, 4)
right = spread({c: ranks.loc[c, "I3"] for c in MINE}, 4)
mid = spread({c: ranks.loc[c, "I2"] for c in MINE}, 4)
for c in MINE:
    y = ranks.loc[c, ["I2", "I1", "I3"]].tolist()     # I1 in the middle: both changes are visible
    ax.plot([0, 1, 2], y, "o-", color=COL[c], lw=2)
    ax.text(-0.08, mid[c], f"{NAMES[c]} {y[0]}", ha="right", va="center", color=COL[c])
    ax.text(2.08, right[c], f"{y[2]} {NAMES[c]}", ha="left", va="center", color=COL[c])
    dy = {"IND": 7, "GTM": -13}.get(c, 7)          # keeps India and Guatemala apart
    ax.annotate(str(y[1]), (1, y[1]), xytext=(0, dy), textcoords="offset points",
                ha="center", color=COL[c])
ax.set_xticks([0, 1, 2], ["I2\ngeometric, 5 scores", "I1\narithmetic, 5 scores",
                          "I3\narithmetic, 6 scores"])
ax.set_xlim(-0.7, 2.7)
ax.invert_yaxis()
ax.set_ylabel("World rank among 137 (1 = highest)")
ax.set_title("Figure 1. World ranks under three indices")
save(fig, "fig1_slopegraph")

# ---------- Question 2 ----------
data = cross.copy()
data["gdppc_ppp"] = np.log(data["gdppc_ppp"])
corr = data.corr(method="spearman")
dist = (1 - corr).to_numpy(copy=True)
np.fill_diagonal(dist, 0)
order = leaves_list(linkage(squareform(dist, checks=False), method="average",
                            optimal_ordering=True))
corr_o = corr.iloc[order, order]

mean_abs = (corr.abs().sum() - 1) / (len(corr) - 1)
print("\nQ2 mean |Spearman r| with the other seven\n", mean_abs.sort_values().round(3))

fig, ax = plt.subplots(figsize=(8, 6.5))
sns.heatmap(corr_o, cmap="RdBu_r", vmin=-1, vmax=1, center=0, annot=True, fmt=".2f",
            square=True, cbar_kws={"label": "Spearman r"}, ax=ax)
ax.set_title("Figure 2a. Rank correlations, 137 countries (GDP in logs)")
save(fig, "fig2a_heatmap")

fig, axes = plt.subplots(2, 3, figsize=(11, 7), sharex=True, sharey=True)
x = np.arange(len(sc.columns))
for ax, c in zip(axes.flat, MINE):
    ax.plot(x, sc.median(), "o--", color="grey", label="World median (137)")
    ax.plot(x, sc.loc[c], "o-", color=COL[c], lw=2, label="Country")
    ax.set_title(NAMES[c], color=COL[c])
    ax.set_ylim(0, 1.03)
    ax.set_xticks(x, sc.columns, rotation=45, ha="right")
axes[0, 0].legend(frameon=False, loc="lower left")
fig.suptitle("Figure 2b. Goalpost score profiles (0-1)")
fig.tight_layout()
save(fig, "fig2b_profiles")
print("\nProfiles\n", sc.loc[MINE].round(2).T, "\nMedian\n", sc.median().round(2))

# ---------- Panel (Questions 3-4) ----------
mpd = pd.read_csv(BASE + "mpd2023.csv")
mpd = mpd[mpd["year"].between(1950, 2022)]
wide = mpd.pivot(index="year", columns="countrycode", values="gdppc")
wide = wide.dropna(axis=1).drop(columns=["RUS", "SUN", "CSK", "YUG"], errors="ignore")
print("\nPanel countries:", wide.shape[1])
assert wide.shape == (73, 141)

# ---------- Question 3 ----------
def hp_trend(y, lam=100):
    """Hodrick-Prescott trend: solves (I + lam * D'D) trend = y."""
    n = len(y)
    D = np.diff(np.eye(n), n=2, axis=0)
    return pd.Series(np.linalg.solve(np.eye(n) + lam * D.T @ D, y.to_numpy()), index=y.index)

y = wide[FOCUS]
ly = np.log(y)
ma = ly.rolling(5, center=True).mean()      # needs 2 years on each side
hp = hp_trend(ly)
growth = 100 * (ly[2022] - ly[1950]) / 72
print(f"\nQ3 base year {BASE_YEAR}; average growth 1950-2022: {growth:.2f}%")
print(pd.DataFrame({"log_gdp": ly, "MA5": ma, "HP": hp}).loc[2018:2022].round(4))

fig, axes = plt.subplots(2, 2, figsize=(11, 7.5))
a, b, c_, d = axes.flat
a.plot(y, color=COL[FOCUS]); a.set_title("(a) Level, linear axis")
a.set_ylabel("GDP per capita (2011 int. $)")
b.plot(y, color=COL[FOCUS]); b.set_yscale("log"); b.set_title("(b) Level, log axis")
ticks = [10000, 20000, 40000, 60000]
b.set_yticks(ticks, [f"{t:,}" for t in ticks]); b.minorticks_off()
b.set_ylabel("GDP per capita (log scale)")
c_.plot(100 * y / y[BASE_YEAR], color=COL[FOCUS]); c_.axhline(100, color="grey", lw=0.8)
c_.axvline(BASE_YEAR, color="grey", lw=0.8, ls=":")
c_.set_title(f"(c) Index, {BASE_YEAR} = 100"); c_.set_ylabel("Index")
d.plot(ly, color="grey", label="log GDP per capita")
d.plot(ma, color="#0072B2", label="Centred 5-year MA")
d.plot(hp, color="#D55E00", ls="--", label="HP trend (lambda=100)")
d.set_title("(d) Trend estimates"); d.set_ylabel("Natural log"); d.legend(frameon=False)
fig.suptitle(f"Figure 3. {NAMES[FOCUS]}: GDP per capita, 1950-2022")
fig.tight_layout()
save(fig, "fig3_four_views")

# ---------- Question 4 ----------
# 4a: all countries in grey, mine highlighted
fig, ax = plt.subplots(figsize=(10, 6.5))
ax.plot(wide.index, wide.values, color="lightgrey", lw=0.6)
ax.set_yscale("log")
ends = spread({c: np.log(wide.loc[2022, c]) for c in MINE}, 0.17)
for c in MINE:
    ax.plot(wide[c], color=COL[c], lw=2)
    ax.text(2023, np.exp(ends[c]), NAMES[c], color=COL[c], va="center")
ax.set_xlim(1950, 2033)
ax.set_xticks(range(1950, 2021, 10))
ax.set_ylabel("GDP per capita (2011 int. $, log scale)")
ax.set_title("Figure 4a. 141 countries, 1950-2022")
save(fig, "fig4a_spaghetti")

# 4b: event time
fig, ax = plt.subplots(figsize=(10, 6))
print("\nQ4 doubling years")
for c in MINE:
    hit = wide.index[wide[c] >= 2 * wide.loc[1950, c]]
    if len(hit) == 0:
        print(f"  {c}: never doubled")
        continue
    t0 = hit[0]
    print(f"  {c}: {t0}")
    s = 100 * wide[c] / wide.loc[t0, c]
    s.index = s.index - t0
    s = s.loc[-10:25]
    ax.plot(s, color=COL[c], lw=2, label=f"{NAMES[c]} (t=0 in {t0})")
ax.axvline(0, color="grey", ls=":"); ax.axhline(100, color="grey", lw=0.8)
ax.set_xlabel("Years from doubling year"); ax.set_ylabel("GDP per capita (t=0 = 100)")
ax.set_title("Figure 4b. Growth before and after doubling 1950 income")
ax.legend(frameon=False)
save(fig, "fig4b_event_time")

# 4c: sigma convergence (sample standard deviation)
log_all = np.log(wide)
sd_mine = log_all[MINE].std(axis=1)
sd_all = log_all.std(axis=1)
print(f"\nSD of log GDPpc, six: 1950 = {sd_mine[1950]:.2f}, 2022 = {sd_mine[2022]:.2f}")
print(f"SD of log GDPpc, 141: 1950 = {sd_all[1950]:.2f}, 2022 = {sd_all[2022]:.2f}")

fig, ax = plt.subplots(figsize=(9, 5))
ax.plot(sd_mine, color="#D55E00", lw=2, label="My six countries")
ax.plot(sd_all, color="grey", lw=2, label="All 141 countries")
ax.set_ylim(0); ax.set_ylabel("SD of log GDP per capita")
ax.set_title("Figure 4c. Sigma convergence, 1950-2022")
ax.legend(frameon=False)
save(fig, "fig4c_sigma")
