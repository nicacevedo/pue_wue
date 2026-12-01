"""Power-cost vs water trade-off for all 39 model combinations (tower-only), by normalized weighted sum.

  J(lam) = lam * E_hat + (1 - lam) * W_hat,   E_hat = (E - E*) / (E_N - E*),   W_hat = (W - W*) / (W_N - W*)
  E = electricity cost sum(price * P_fac) ($), W = water consumed (m3). Utopia (E*, W*) and nadir (E_N, W_N) come from
  the reference P3-W0-C3 at lam = 1 (power only) and lam = 0 (water only), and are shared by all combinations.
  Equivalent to minimizing E + p_W * W with water price p_W = (1 - lam) / lam * (E_N - E*) / (W_N - W*) ($/m3).
  Each combination optimizes J with its own models (workload DP + hourly HX / tower-approach choice); "real" = its
  workload schedule re-scored with P3-W0-C3, which re-picks the hourly HX choice under the same J.
  Fan decision (--joint-tower) is run for P3-W0-C3 and P3-W4-C3, on the same normalization.
Run from SPECpower_full_suite_bundle:  python Tradeoff_figs/tradeoff.py run syn|nyc   then   python Tradeoff_figs/tradeoff.py plot"""
import os, sys, itertools
from pathlib import Path
sys.path.insert(0, os.getcwd())
import numpy as np, pandas as pd

OUT = Path("Tradeoff_figs"); REF, W4C = "P3-W0-C3", "P3-W4-C3"
LAMS = [0, .1, .25, .5, .75, .9, 1]; EPS = 1e-4                  # endpoints: tiny weight on the other objective
SETS = {"syn": ("Synthetic (5 days)", ["--tower-only"]), "nyc": ("NYC May 13-17 2024", ["--real", "--tower-only"])}

def model(argv):                                                  # cooling_sim model part, no run
    sys.argv = ["cooling_sim.py"] + argv; src = open("cooling_sim.py").read(); ns = {"__name__": "cooling_sim"}
    exec(src[:src.index("# Simulate and store results")], ns); ns["C_WD"] = ns["C_DIS"] = 0.; return ns

def run_one(ns, combo, day, aE, aW):                              # optimize aE*E + aW*W; predicted and real outputs
    tdb, twb = ns["use"](day); price = ns["DAYS"][day][2]; ns["PRICE"] = aE * price
    sol = ns["solve"](*combo, tdb, twb, aW)
    if sol is None: return None
    x, g, sp = sol
    f = ns["flows"](x, g, sp, *combo, tdb, twb, aW); r = ns["flows"](x, g, sp, *ns["REF_M"], tdb, twb, aW)
    out = dict(E=(price * f["P_fac"]).sum(), W=f["V_cons"].sum(), MWh=f["P_fac"].sum() / 1e3,
               rE=(price * r["P_fac"]).sum(), rW=r["V_cons"].sum(), rMWh=r["P_fac"].sum() / 1e3,
               IT_MWh=f["P_IT"].sum() / 1e3, h_hx=int((r["tower_app"] > 0).sum()),
               app=float(np.mean(np.where(r["tower_app"] == 0, 4., np.abs(r["tower_app"])))),
               feas=bool(((r["P_fac"] <= ns["P_DC_MAX"] + 1e-6) & r["ok"]).all()))
    return out

def weights(lam, N):                                              # (aE, aW) for normalized J; N = (E*, E_N, W*, W_N)
    dE, dW = N[1] - N[0], N[3] - N[2]
    lam = min(max(lam, EPS), 1 - EPS)
    return lam / dE, (1 - lam) / dW

if sys.argv[1] == "run":
    key = sys.argv[2]; name, argv = SETS[key]
    ns, nj = model(argv), model(argv + ["--joint-tower"])
    days = list(ns["DAYS"]); ref = ns["REF_M"]
    # normalization: reference at the two endpoints (raw scale s from the default-price optimum)
    d0 = [run_one(ns, ref, d, 1., 0.) for d in days]
    s = sum(o["E"] for o in d0) / sum(o["W"] for o in d0)         # $ per m3 scale
    e1 = [run_one(ns, ref, d, 1., EPS * s) for d in days]         # power only
    w1 = [run_one(ns, ref, d, EPS, s) for d in days]              # water only
    N = (sum(o["E"] for o in e1), sum(o["E"] for o in w1), sum(o["W"] for o in w1), sum(o["W"] for o in e1))
    rows = []
    jobs = [(ns, "rule", c) for c in ns["COMBOS"]] + [(nj, "fan decision", c) for c in [(3, 0, 3), (3, 4, 3)]]
    for lam, (m, ctl, c), d in itertools.product(LAMS, jobs, days):
        aE, aW = weights(lam, N); o = run_one(m, c, d, aE, aW)
        rows.append(dict(dataset=name, lam=lam, control=ctl, combo=f"P{c[0]}-W{c[1]}-C{c[2]}", day=d,
                         Estar=N[0], EN=N[1], Wstar=N[2], WN=N[3], pW=(aW / aE), **(o or dict(feas=False))))
        print(f"{key} lam={lam} {ctl} {rows[-1]['combo']} {d}", flush=True)
    pd.DataFrame(rows).to_csv(OUT / f"tradeoff_{key}.csv", index=False)
    sys.exit()

# ------------------------------------------------------------------ plot + report ------------------------------------------
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
SER = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]       # validated categorical order (dataviz reference)
SEQ = LinearSegmentedColormap.from_list("seq", ["#ffffff", "#cce3fd", "#6aabf1", "#1757ac"])
plt.rcParams.update({"font.size": 9, "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 10, "axes.titlecolor": INK})
D = pd.concat([pd.read_csv(OUT / f"tradeoff_{k}.csv") for k in SETS])
A = D.groupby(["dataset", "lam", "control", "combo"]).agg(
        E=("E", "sum"), W=("W", "sum"), rE=("rE", "sum"), rW=("rW", "sum"), MWh=("MWh", "sum"), rMWh=("rMWh", "sum"),
        IT=("IT_MWh", "sum"), h_hx=("h_hx", "sum"), app=("app", "mean"), feas=("feas", "all"), pW=("pW", "first"),
        Es=("Estar", "first"), EN=("EN", "first"), Ws=("Wstar", "first"), WN=("WN", "first")).reset_index()
for p in ("", "r"):
    A[p + "Eh"] = (A[p + "E"] - A.Es) / (A.EN - A.Es); A[p + "Wh"] = (A[p + "W"] - A.Ws) / (A.WN - A.Ws)
A["J"] = A.lam * A.rEh + (1 - A.lam) * A.rWh
Jref = A[(A.combo == REF) & (A.control == "rule")].set_index(["dataset", "lam"]).J
A["regret"] = 100 * (A.J - Jref.reindex(pd.MultiIndex.from_frame(A[["dataset", "lam"]])).to_numpy())   # points of range
names = [v[0] for v in SETS.values()]
R = A[A.control == "rule"]; F = A[A.control == "fan decision"]
order = [f"P{p}-W{w}-C{c}" for p in (1, 2, 3) for w in range(5) for c in (1, 2, 3) if w < 4 or c == 3]
lamlab = lambda l: f"{l:g}"

# (1) frontier in raw units: reference (rule), reference + fan decision, W4 + fan decision (W4 decisions, scored with W0)
fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
for a, nm in zip(ax, names):
    for k, (sub, lab, ls, col) in enumerate([(R[(R.dataset == nm) & (R.combo == REF)], "P3-W0-C3 (reference)", "-", SER[0]),
                                            (F[(F.dataset == nm) & (F.combo == REF)], "P3-W0-C3 + fan decision", (0, (4, 2)), SER[1]),
                                            (F[(F.dataset == nm) & (F.combo == W4C)], "P3-W4-C3 + fan decision: W4 decisions, scored with W0", ":", SER[2])]):
        sub = sub.sort_values("lam")
        a.plot(sub.rE / 1e3, sub.rW, ls=ls, color=col, lw=2, marker="o", ms=5, label=lab, zorder=3 - k * .1)
        if k == 0:
            for n_, (_, r_) in enumerate(sub.iterrows()):
                a.annotate(f"λ={lamlab(r_.lam)}", (r_.rE / 1e3, r_.rW), textcoords="offset points",
                           xytext=(6, 5) if n_ % 2 else (-8, -12), fontsize=7.5, color=INK2)
    r0 = R[(R.dataset == nm)].iloc[0]
    a.add_patch(plt.Rectangle((r0.Es / 1e3, r0.Ws), (r0.EN - r0.Es) / 1e3, r0.WN - r0.Ws, fill=False, ec=INK2, lw=.8,
                              ls=(0, (2, 2)), label="normalization box (schedule-only λ=1 and λ=0 ends)"))
    a.plot(r0.Es / 1e3, r0.Ws, marker="*", ms=11, color=INK, ls="none",
           label="utopia = (cost at λ=1, water at λ=0)")
    a.plot(r0.EN / 1e3, r0.WN, marker="X", ms=8, color=INK2, ls="none", label="nadir = (cost at λ=0, water at λ=1)")
    a.set(xlabel="Electricity cost (k$, 5 days)", ylabel="Water consumed (m³, 5 days)"); a.grid(color=GRID, lw=.6)
    a.set_title(nm, loc="left")
ax[0].legend(frameon=False, fontsize=8, loc="center right")
fig.tight_layout(); fig.savefig(OUT / "frontier.png", dpi=150); plt.close(fig)

# (2) normalized frontier by layer (real outcomes), one layer varied at a time around the reference
fig, ax = plt.subplots(2, 3, figsize=(13, 7.6), sharex=True, sharey=True)
groups = [("Vary P (W0, C3)", ["P1-W0-C3", "P2-W0-C3", "P3-W0-C3"]),
          ("Vary W (P3, C3)", ["P3-W0-C3", "P3-W1-C3", "P3-W2-C3", "P3-W3-C3", "P3-W4-C3"]),
          ("Vary C (P3, W0)", ["P3-W0-C1", "P3-W0-C2", "P3-W0-C3"])]
for i, nm in enumerate(names):
    for j, (title, combos) in enumerate(groups):
        a = ax[i, j]
        for k, c in enumerate(combos):
            sub = R[(R.dataset == nm) & (R.combo == c)].sort_values("lam")
            a.plot(sub.rEh, sub.rWh, color=SER[k], lw=2.4 if c == REF else 1.5, marker="o", ms=4,
                   ls="-" if k < 4 else (0, (4, 2)), label=c.split("-")[j] if j else c[:2], zorder=4 if c == REF else 3)
        a.plot(0, 0, marker="*", ms=10, color=INK, ls="none")
        a.grid(color=GRID, lw=.6); a.set_title(f"{nm}: {title}", loc="left", fontsize=9)
        if i == 1: a.set_xlabel("Normalized electricity cost Ê (0 = utopia, 1 = nadir)")
        if j == 0: a.set_ylabel("Normalized water Ŵ")
        if i == 0: a.legend(frameon=False, fontsize=8)
fig.tight_layout(); fig.savefig(OUT / "frontier_by_layer.png", dpi=150); plt.close(fig)

# (3) regret heatmap: combinations x lambda, normalized points
fig, ax = plt.subplots(1, 2, figsize=(12, 10.5))
vmax = max(1e-9, R.regret.max())
for a, nm in zip(ax, names):
    M = R[R.dataset == nm].pivot(index="combo", columns="lam", values="regret").reindex(order)
    a.imshow(M.to_numpy(), cmap=SEQ, vmin=0, vmax=vmax, aspect="auto")
    for (y, x), v in np.ndenumerate(M.to_numpy()):
        a.text(x, y, "inf." if np.isnan(v) else f"{v:.2f}", ha="center", va="center", fontsize=6.8, color=INK)
    a.set_xticks(range(len(LAMS)), [f"λ={lamlab(l)}" for l in LAMS]); a.set_yticks(range(len(order)), order, fontsize=7.5)
    a.tick_params(length=0); [s.set_visible(False) for s in a.spines.values()]
    a.set_title(f"{nm}\nRegret: real J minus reference optimum (points of the 0–100 range)", loc="left", fontsize=9)
fig.tight_layout(); fig.savefig(OUT / "regret_heatmap.png", dpi=150); plt.close(fig)
A.to_csv(OUT / "tradeoff_totals.csv", index=False)

# ------------------------------------------------------------------ report -------------------------------------------------
TARIFF = 2.0 * 4 / 3 + 2.5 / 3 + 10.                              # $/m3 consumed in the base runs (intake + discharge + scarcity)
md = ["# Power cost vs water: trade-off across model combinations\n",
      "Tower-only boundary; the 39 combinations (36 + P1–P3 × W4 × C3) and the reference with the fan decision; "
      "5 synthetic days and NYC May 13–17, 2024. Built by `Tradeoff_figs/tradeoff.py` (`run syn`, `run nyc`, then `plot`).\n",
      "## Method\n",
      "- **Objectives:** electricity cost $E=\\sum_t c_{e,t}P^{fac}_t$ (\\$) and water consumed $W=\\sum_t W^{cons}_t$ (m³). "
      "Every water cost in the model is proportional to $W^{cons}$ (withdrawal = 4/3, discharge = 1/3 of it), so minimizing water cost = minimizing water consumed.",
      "- **Normalized weighted sum:** $J(\\lambda)=\\lambda\\,\\hat E+(1-\\lambda)\\,\\hat W$, with $\\hat E=\\frac{E-E^*}{E^N-E^*}$, $\\hat W=\\frac{W-W^*}{W^N-W^*}$.",
      "  - Utopia $(E^*,W^*)$: each objective's own minimum.",
      "  - Nadir $(E^N,W^N)$: each objective's value at the other's optimum.",
      "  - Both come from the reference P3-W0-C3 at $\\lambda=1$ and $\\lambda=0$, and are shared by all combinations, so every combination optimizes the same preference.",
      "  - $\\lambda=0$ and $1$ put a weight of $10^{-4}$ on the other objective, to break ties toward non-dominated points.",
      "- **Same as a water price:** shifts and scalings don't change the optimum, so $J$ is minimized by $E+p_W W$ with $p_W=\\frac{1-\\lambda}{\\lambda}\\frac{E^N-E^*}{W^N-W^*}$ (\\$/m³).",
      f"  - The base runs charge \\${TARIFF:.1f}/m³ (intake \\$2.0 × 4/3, discharge \\$2.5 × 1/3, scarcity \\$10).",
      "- **What each combination optimizes:** the workload schedule (exact DP), and every hour the HX on/off (plus the tower approach with the fan decision), all for $J(\\lambda)$ with its own models.",
      "- **Real outcome:** the combination's schedule re-scored with P3-W0-C3. The reference re-picks the hourly HX choice under the same $J$.",
      "- **Regret:** $J_{real}-J^*_{ref}$, in points of the normalized range (100 = the whole utopia-to-nadir range).\n",
      "## Normalization (reference P3-W0-C3)\n",
      "| Dataset | $E^*$ (\\$) | $E^N$ (\\$) | Range $E$ | $W^*$ (m³) | $W^N$ (m³) | Range $W$ | 1 regret point | $\\lambda$ at the base tariff |",
      "|---|---:|---:|---:|---:|---:|---:|---|---:|"]
info = {}
for nm in names:
    r0 = A[A.dataset == nm].iloc[0]; dE, dW = r0.EN - r0.Es, r0.WN - r0.Ws; k = dE / dW
    lam_t = k / (k + TARIFF); info[nm] = dict(dE=dE, dW=dW, lam_t=lam_t, r0=r0)
    md.append(f"| {nm} | {r0.Es:,.0f} | {r0.EN:,.0f} | {dE:,.0f} ({100*dE/r0.Es:.1f}%) | {r0.Ws:.1f} | {r0.WN:.1f} | "
              f"{dW:.2f} ({100*dW/r0.Ws:.1f}%) | \\${dE/100:.2f} or {dW/100:.3f} m³ | {lam_t:.2f} |")
# insights
ins = []
for nm in names:
    rr = R[(R.dataset == nm) & (R.combo == REF)].set_index("lam"); ff = F[(F.dataset == nm) & (F.combo == REF)].set_index("lam")
    dom = [l for l in LAMS if l < 1 and ff.rE[l] <= rr.rE[l] + 1e-6 and ff.rW[l] <= rr.rW[l] + 1e-6]
    l9 = .9; info[nm].update(fdW=100 * (ff.rW[l9] / rr.rW[l9] - 1), fdE=100 * (ff.rE[l9] / rr.rE[l9] - 1),
                             fmin=100 * (ff.rW.min() / info[nm]["r0"].Ws - 1), dom=dom,
                             pw5=rr.pW[.5])
lay = lambda sub, f: sub[[f(c) for c in sub.combo]].regret.mean()
def layer_tab(nm):
    sub = R[R.dataset == nm]; cols = ["P1", "P2", "P3", "W0", "W1", "W2", "W3", "W4", "C1", "C2", "C3"]
    T = pd.DataFrame({c: [lay(sub[sub.lam == l], (lambda c_: (lambda x: c_ in x.split("-")))(c)) for l in LAMS] for c in cols}, index=LAMS)
    return T
LT = {nm: layer_tab(nm) for nm in names}
S_, N_ = info[names[0]], info[names[1]]
lo = lambda nm, c: LT[nm].loc[[0, .1, .25], c].mean(); hi = lambda nm, c: LT[nm].loc[[.75, .9, 1], c].mean()
md += ["\n## Key insights\n",
       f"1. **Scheduling alone trades little.** Between the power-only and water-only optima, electricity cost varies by {100*S_['dE']/S_['r0'].Es:.1f}% "
       f"(synthetic) / {100*N_['dE']/N_['r0'].Es:.1f}% (NYC), and water by only {100*S_['dW']/S_['r0'].Ws:.1f}% / {100*N_['dW']/N_['r0'].Ws:.1f}%. "
       "Normalized numbers magnify these small ranges, so read regrets together with the point values in the table above.",
       f"2. **Equal weights are not equal money.** $\\lambda=0.5$ means a water price of \\${S_['pw5']:,.0f}/m³ (synthetic) / \\${N_['pw5']:,.0f}/m³ (NYC). "
       f"The base tariff (\\${TARIFF:.1f}/m³) corresponds to $\\lambda\\approx${S_['lam_t']:.2f} / {N_['lam_t']:.2f}: realistic prices sit near the power-only end.",
       f"3. **The fan decision moves the whole frontier.** With hourly tower-approach choice, water reaches {S_['fmin']:+.1f}% / {N_['fmin']:+.1f}% "
       f"below the schedule-only water minimum $W^*$. At $\\lambda=0.9$ it changes water by {S_['fdW']:+.1f}% / {N_['fdW']:+.1f}% and electricity cost by "
       f"{S_['fdE']:+.1f}% / {N_['fdE']:+.1f}% vs schedule-only control. It is better on both objectives at λ = "
       f"{', '.join(lamlab(l) for l in S_['dom']) or 'none'} (synthetic) and {', '.join(lamlab(l) for l in N_['dom']) or 'none'} (NYC). "
       "Operating the tower is the larger lever; shifting work is the smaller one.",
       f"4. **Which model layer matters depends on the weight.** Water-weighted ($\\lambda\\le0.25$): W1/W2 have the largest regret "
       f"({lo(names[0],'W1'):.0f}/{lo(names[0],'W2'):.0f} vs W3 {lo(names[0],'W3'):.0f}, W4 {lo(names[0],'W4'):.0f} points, synthetic; "
       f"{lo(names[1],'W1'):.0f}/{lo(names[1],'W2'):.0f} vs {lo(names[1],'W3'):.0f}, {lo(names[1],'W4'):.0f}, NYC). "
       "Their water per kWh doesn't change with weather, so they can't steer the schedule to water-cheap hours. "
       f"Power-weighted ($\\lambda\\ge0.75$): P1 dominates regret ({hi(names[0],'P1'):.0f} vs P3 {hi(names[0],'P3'):.0f} synthetic; "
       f"{hi(names[1],'P1'):.0f} vs {hi(names[1],'P3'):.0f} NYC). C1/C2 add less.",
       "5. **W3 and W4 are the safe water models across all weights.** W4's decisions with the fan decision land on almost the same real frontier as W0's (dotted vs dashed in Fig. 1).",
       f"6. **Every combination is feasible at every weight** ({int((~A.feas).sum())} infeasible runs).\n",
       "## Figures\n",
       "![Frontier](../../Tradeoff_figs/frontier.png)\n",
       "*Fig. 1. Real electricity cost vs water consumed, 5 days. Blue: reference, schedule-only control. Orange: with the fan decision. "
       "Green: decisions made with W4 (with the fan decision), scored with W0; not measured data. Dotted box: the normalization. Star = utopia, i.e. the λ=1 cost and the λ=0 water; X = nadir, i.e. the λ=0 cost and the λ=1 water (both schedule-only, so the fan-decision curves fall below the box).*\n",
       "- **Shape:** the schedule-only curve is an L. Most of the water saving comes from $\\lambda$ near 1 (cheap), and further cuts cost much more electricity.",
       "- **Fan decision:** adding it shifts the curve down by several m³ at almost no extra cost.\n",
       "![By layer](../../Tradeoff_figs/frontier_by_layer.png)\n",
       "*Fig. 2. Real normalized frontiers, one model layer varied at a time around the reference (thick). Closer to the star is better.*\n",
       "- **P1:** its curve sits right of and above the reference, most of all in NYC, where it misses the cheap hours.",
       "- **W2:** its curve folds back at low $\\lambda$: asking it for more water savings gives *more* real water and more cost. Its weather terms are additive, so "
       "its water per kWh doesn't respond to weather, and its schedule shifts don't match the real water.",
       "- **W3 and W4:** on top of the reference.\n",
       "![Regret heatmap](../../Tradeoff_figs/regret_heatmap.png)\n",
       "*Fig. 3. Regret for every combination and weight (points of the normalized range).*\n",
       "- **Pattern:** read down a column for one weight. The dark band moves from the W1/W2 rows (water-weighted) to the P1 rows (power-weighted).",
       "- **NYC scale:** NYC points are larger because its range is tiny: 1 point = \\$1.26 or 0.019 m³.\n",
       "## Trial summaries (reference)\n"]
for nm in names:
    md += [f"### {nm}\n",
           "| λ | Water price (\\$/m³) | Electricity cost (\\$) | Water (m³) | Energy (MWh) | HX hours | Ê | Ŵ | Fan decision: cost (\\$) | Fan decision: water (m³) | Fan decision: mean approach (K) | Median / max regret (worst) |",
           "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for l in LAMS:
        r_ = R[(R.dataset == nm) & (R.combo == REF) & (R.lam == l)].iloc[0]; f_ = F[(F.dataset == nm) & (F.combo == REF) & (F.lam == l)].iloc[0]
        sub = R[(R.dataset == nm) & (R.lam == l)]; w_ = sub.loc[sub.regret.idxmax()]
        pw = "∞" if l == 0 else ("0" if l == 1 else f"{r_.pW:,.0f}")
        md.append(f"| {lamlab(l)} | {pw} | {r_.rE:,.0f} | {r_.rW:.1f} | {r_.rMWh:.1f} | {r_.h_hx:.0f} | {r_.rEh:.2f} | {r_.rWh:.2f} | "
                  f"{f_.rE:,.0f} | {f_.rW:.1f} | {f_.app:.1f} | {sub.regret.median():.1f} / {w_.regret:.1f} ({w_.combo}) |")
    md += ["", f"Mean regret by layer (points; each model averaged over the other two layers):\n",
           "| λ | " + " | ".join(LT[nm].columns) + " |", "|---:|" + "---:|" * len(LT[nm].columns)]
    for l, row in LT[nm].iterrows(): md.append(f"| {lamlab(l)} | " + " | ".join(f"{v:.1f}" for v in row) + " |")
    md.append("")
md += ["## Notes and caveats\n",
       "- **Supported points only.** A weighted sum finds only points on the convex hull of the frontier. With seven weights the curve between them is interpolated, not computed.",
       "- **Equal weights depend on the normalization.** $E^N-E^*$ and $W^N-W^*$ come from this reference and these 5 days. Another period or model gives other ranges, so the same λ means a different water price.",
       "- **Real values use W0 physics.** As in the other summaries, the reference model defines the outcome. Regret measures decision quality if the reference is right.",
       "- **Fan decision normalization.** Its curve uses the schedule-only normalization, so its Ŵ is negative: it beats the schedule-only water minimum.",
       "- **Illustrative inputs.** Synthetic days, one week in NYC, assumed equipment curves: read the shapes and orderings, not the absolute values.",
       "- **Data:** `Tradeoff_figs/tradeoff_syn.csv` / `tradeoff_nyc.csv` (per day), `Tradeoff_figs/tradeoff_totals.csv` (5-day totals with Ê, Ŵ, J, regret)."]
abl = OUT / "ablation_section.md"                               # decision ablation (ablation.py), before the notes
if abl.exists():
    i = md.index("## Notes and caveats\n"); md = md[:i] + [abl.read_text()] + md[i:]
(Path("my_docs_md/Results") / "power_water_tradeoff.md").write_text("\n".join(md) + "\n")
print("\n".join(md[:60]))
