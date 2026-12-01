"""Summary of all 36 model combinations (P1-3 x W0-3 x C1-3), tower-only boundary, plus the new pieces:
C3 + fan decision (--joint-tower, approach chosen every hour) and W4 (measured-tower water model with fan speed,
evaluated after the fact on the reference P3-W0-C3 hourly tower states; not in the optimizer).
Inputs: Sim_figs/tower_only[/joint] (5 synthetic days) and Sim_figs/test/tower_only[/joint] (NYC May 13-17 2024).
Run from SPECpower_full_suite_bundle: python Combos_figs/make_combos_figs.py"""
import os, sys
from pathlib import Path
sys.path.insert(0, os.getcwd())                               # cooling_sim imports refine_water_validation
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm

OUT = Path("Combos_figs"); REF = "P3-W0-C3"
SETS = {"Synthetic (5 days)": ("Sim_figs/tower_only", ["--tower-only"]),
        "NYC May 13-17 2024": ("Sim_figs/test/tower_only", ["--real", "--tower-only"])}
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
SER = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]     # validated categorical order (dataviz reference)
DIV = LinearSegmentedColormap.from_list("div", ["#1757ac", "#84b9f3", "#efefef", "#f18a59", "#dc3c3d"])
SEQ = LinearSegmentedColormap.from_list("seq", ["#ffffff", "#cce3fd", "#6aabf1", "#1757ac"])
W4 = (1.115, .0113, -.0025, -.280, .0592)                    # W/Q (L/kWh) = b0 + b1 Twb + b2 D + b3 f + b5 f D
plt.rcParams.update({"font.size": 9, "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 10, "axes.titlecolor": INK})

def model(argv):                                              # cooling_sim model part (weather, CAP_REJ), no run
    sys.argv = ["cooling_sim.py"] + argv; src = open("cooling_sim.py").read(); ns = {"__name__": "cooling_sim"}
    exec(src[:src.index("# Simulate and store results")], ns); return ns

def totals(path):
    t = pd.read_csv(f"{path}/cooling_sim_totals.csv")
    g = t.groupby("combo").agg(E=("E_fac", "sum"), W=("V_cons", "sum"), C=("cost", "sum"), rE=("real_E_fac", "sum"),
                               rW=("real_V_cons", "sum"), rC=("real_cost", "sum"), PUE=("PUE", "mean"),
                               feas=("feasible", "all"))
    g["regret"] = 100 * (g.rC / g.loc[REF, "rC"] - 1)
    g["Ebias"], g["Wbias"] = 100 * (g.E / g.rE - 1), 100 * (g.W / g.rW - 1)
    return g

def w4_hourly(h, ns):                                         # W4 on the reference hourly states, m3/h
    T = {d: ns["use"](d) for d in h.day.unique()}
    tdb = np.concatenate([T[d][0] for d in h.day.unique()]); twb = np.concatenate([T[d][1] for d in h.day.unique()])
    s = np.clip(h.P_tower_fan.to_numpy() / (ns["FAN"] * ns["CAP_REJ"]), 0, 1) ** (1 / 3)   # airflow fraction
    D = tdb - twb                                             # f = s assumed (pilot: frequency != airflow)
    lam = W4[0] + W4[1] * twb + W4[2] * D + W4[3] * s + W4[4] * s * D
    return np.where(h.Q_rej > 0, h.Q_rej.to_numpy() * lam / 1e3, 0.)

W4C = "P3-W4-C3"
pct = lambda a, b: 100 * (a / b - 1)
rows = {}
for name, (path, argv) in SETS.items():
    ns = model(argv); g = totals(path)
    hr = pd.read_csv(f"{path}/cooling_sim_hourly.csv"); hj = pd.read_csv(f"{path}/joint/cooling_sim_hourly.csv")
    ref = hr[hr.combo == REF].reset_index(drop=True); jref = hj[hj.combo == REF].reset_index(drop=True)
    r4 = hr[hr.combo == W4C].reset_index(drop=True); j4 = hj[hj.combo == W4C].reset_index(drop=True)
    gj = totals(f"{path}/joint")                              # joint run: real = scored with P3-W0-C3 + fan decision
    extra = pd.DataFrame({c: gj.loc[[REF, W4C], c].to_numpy() for c in ("E", "W", "C", "PUE")},
                         index=["P3-W0-C3 + fan decision", "P3-W4-C3 + fan decision"])
    w4 = dict(raw=w4_hourly(ref, ns).sum(), post=w4_hourly(ref, ns).sum() / ns["K_W4"], g=g.loc[W4C], gj=gj.loc[W4C],
              hx=((ref.f_hx > 0) == (r4.f_hx > 0)).mean(), sched=((ref.x == r4.x) & (ref.train == r4.train)).mean(),
              app=(jref.tower_app == j4.tower_app).mean(), dWj=pct(gj.loc[W4C, "rW"], g.loc[W4C, "rW"]),
              dWj0=pct(gj.loc[REF, "W"], g.loc[REF, "W"]), own=pct(gj.loc[W4C, "W"], g.loc[W4C, "W"]),
              colder=int(((np.where(j4.tower_app == 0, 4, np.abs(j4.tower_app)) - np.where(jref.tower_app == 0, 4, np.abs(jref.tower_app))) < 0).sum()),
              n=len(jref))
    rows[name] = (g, ref, jref, hr, w4, extra, r4, j4)

    # ---- time figure: 2 rows (facility power, water) x 3 columns (vary P, vary W, vary C) ----
    fig, ax = plt.subplots(2, 3, figsize=(13, 5.6), sharex=True, sharey="row")
    groups = [("Vary P (W0, C3)", ["P1-W0-C3", "P2-W0-C3", "P3-W0-C3"], None),
              ("Vary W (P3, C3)", ["P3-W0-C3", "P3-W1-C3", "P3-W2-C3", "P3-W3-C3"], ("W4", r4)),
              ("Vary C (P3, W0)", ["P3-W0-C1", "P3-W0-C2", "P3-W0-C3"], ("C3 + fan decision", jref))]
    t = np.arange(len(ref))
    for j, (title, combos, new) in enumerate(groups):
        for k, c in enumerate(combos):
            d = hr[hr.combo == c]
            for i, col in enumerate(("P_fac", "V_cons")):
                ax[i, j].plot(t, d[col].to_numpy(), color=SER[k], lw=1.6, label=c.split("-")[j] if j else c[:2])
        if new is not None:
            lab, v = new
            if isinstance(v, pd.DataFrame):
                for i, col in enumerate(("P_fac", "V_cons")):
                    ax[i, j].plot(t, v[col].to_numpy(), color=SER[4], lw=1.6, ls=(0, (4, 2)), label=lab)
            else:
                ax[1, j].plot(t, v, color=SER[4], lw=1.6, ls=(0, (4, 2)), label=lab)
        ax[0, j].set_title(title, loc="left"); ax[1, j].legend(frameon=False, fontsize=8, ncol=2)
        for i in range(2):
            ax[i, j].grid(axis="y", color=GRID, lw=.6); ax[i, j].set_xticks(np.arange(0, len(t) + 1, 24))
            for b in range(24, len(t), 24): ax[i, j].axvline(b, color=GRID, lw=.6)
        ax[1, j].set_xlabel("Hour (days back to back)")
    ax[0, 0].set_ylabel("Facility power (kW)"); ax[1, 0].set_ylabel("Water consumed (m³/h)")
    days = list(ref.day.unique()); fig.suptitle(f"{name}: hourly predictions ({', '.join(days)})", x=.01, ha="left",
                                                color=INK, fontsize=11)
    fig.tight_layout(); fig.savefig(OUT / f"time_{'syn' if 'Synth' in name else 'nyc'}.png", dpi=150); plt.close(fig)

# ---- final-quantities figure: 2 datasets x 3 heatmaps (energy bias, water bias, regret) ----
fig, ax = plt.subplots(2, 3, figsize=(13, 7.4))
P_C = [f"P{p}-C{c}" for p in (1, 2, 3) for c in (1, 2, 3)]
for r, (name, (g, *_)) in enumerate(rows.items()):
    for j, (col, title, cmap, norm) in enumerate([
            ("Ebias", "Energy: predicted vs real (%; red = over)", DIV, TwoSlopeNorm(0, -15, 15)),
            ("Wbias", "Water: predicted vs real (%; red = over)", DIV, TwoSlopeNorm(0, -15, 15)),
            ("regret", "Regret: extra real cost (%)", SEQ, plt.Normalize(0, .4))]):
        key = lambda pc, w: f"P{pc[1]}-W{w}-C{pc[-1]}"
        M = np.array([[g.loc[key(pc, w), col] if key(pc, w) in g.index else np.nan for w in range(5)] for pc in P_C])
        ax[r, j].imshow(np.ma.masked_invalid(M), cmap=cmap, norm=norm, aspect="auto")
        ax[r, j].set_facecolor("#f9f9f9")
        for (a, b), v in np.ndenumerate(M):
            ax[r, j].text(b, a, "n/a" if np.isnan(v) else (f"{v:+.1f}" if col != "regret" else f"{v:.2f}"),
                          ha="center", va="center", fontsize=7.5, color=INK2 if np.isnan(v) else INK)
        ax[r, j].set_xticks(range(5), [f"W{w}" for w in range(5)]); ax[r, j].set_yticks(range(9), P_C)
        ax[r, j].tick_params(length=0); [s.set_visible(False) for s in ax[r, j].spines.values()]
        ax[r, j].set_title(f"{name}\n{title}", loc="left", fontsize=9)
fig.tight_layout(); fig.savefig(OUT / "totals_heatmaps.png", dpi=150); plt.close(fig)

# ---- markdown: setup, insights, figures, tables, notes ----
pct = lambda a, b: 100 * (a / b - 1)
rng = lambda s: f"{s.min():+.1f} to {s.max():+.1f}%"
K = {}
for name, (g, ref, jref, hr, w4, extra, r4, j4) in rows.items():
    r0, fd = g.loc[REF], extra.iloc[0]
    sel = lambda f: g[[f(c) for c in g.index]]
    K[name] = dict(r0=r0, dE=pct(fd.E, r0.E), dW=pct(fd.W, r0.W), dC=pct(fd.C, r0.C), w4=w4,
                   c1=rng(sel(lambda c: c.endswith("C1")).Ebias), c2=rng(sel(lambda c: c.endswith("C2")).Ebias),
                   p1=sel(lambda c: c.startswith("P1")).regret, mx=g.regret.max(), feas=g.feas.all(),
                   w1=rng(sel(lambda c: "W1" in c and not c.endswith("C1")).Wbias), refW=r0.W, w3=g.loc["P3-W3-C3", "W"],
                   w23=rng(sel(lambda c: ("W2" in c or "W3" in c) and not c.endswith("C1")).Wbias),
                   w3best=rng(sel(lambda c: "W3" in c and not c.endswith("C1") and not c.startswith("P1")).Wbias),
                   ta=jref.tower_app.to_numpy())               # signed approach: + HX hours, - / 0 chiller hours
S, N = K["Synthetic (5 days)"], K["NYC May 13-17 2024"]
_, ref_s, jref_s, *_ = rows["Synthetic (5 days)"]
hd = (ref_s.day == "hot-dry").to_numpy(); i_pk = int(np.argmax(ref_s.V_cons.to_numpy() * hd))
pk0, pk1 = ref_s.V_cons.iloc[i_pk], jref_s.V_cons.iloc[i_pk]

md = ["# Model combinations: results summary\n",
      "All 36 combinations of the three model layers, plus W4 (3 more, with C3) and the fan decision, on two 5-day datasets. "
      "Built by `Combos_figs/make_combos_figs.py` (rerun to refresh, ~7 s).\n",
      "## Setup\n",
      "| Layer | Models |", "|---|---|",
      "| P: IT power | P1 linear · P2 + curvature · P3 + kink at 10% load and curvature |",
      "| W: tower water | W0 physical tower (Braun, reference) · W1 heat only · W2 heat + weather · W3 heat × weather (W1–W3: USGS fits) |",
      "| C: cooling | C1 constant COP, no free cooling · C2 weather COP + free cooling, fixed 4 K approach · C3 Braun tower, chiller staging and part load |",
      "| New: fan decision | C3 chooses the tower approach every hour (2–10 K; fan speed follows), `--joint-tower` runs |",
      "| New: W4 | measured-tower water model with fan speed (Almería pilot), ÷1.119 to evaporation basis; fan = C3's Braun airflow fraction. In the optimizer with C3 only (C1/C2 have no fan state: n/a) |",
      "",
      "- **Boundary:** tower only (IT + chiller + tower-water pump + tower fan).",
      "- **Datasets:** 5 synthetic days (hot-dry, hot-humid, mild, shoulder, cold) and NYC May 13–17, 2024 (real weather, price and load traces).",
      "- **Predicted:** each combination's own numbers for the schedule it chose.",
      "- **Real:** that schedule re-scored with the reference P3-W0-C3.",
      "- **Bias:** predicted vs real (positive = over-predicts).",
      "- **Regret:** extra real cost vs the reference's own optimum.\n",
      "## Key insights\n",
      f"1. **Every combination is feasible, and decisions are robust.** Regret is at most {S['mx']:.2f}% (synthetic) "
      f"and {N['mx']:.2f}% (NYC). Model choice changes predicted totals far more than it changes the schedule.",
      f"2. **The cooling layer drives energy error.** C1 over-predicts facility energy by {S['c1']} (synthetic) and {N['c1']} (NYC), "
      f"because it has no free cooling and a constant COP (PUE ≈ 1.19 against ≈ 1.09). C2 is within {S['c2']} / {N['c2']}.",
      f"3. **The IT layer drives regret.** P1 has the largest regret, {S['p1'].min():.2f}–{S['p1'].max():.2f}% (synthetic) and "
      f"{N['p1'].min():.2f}–{N['p1'].max():.2f}% (NYC), and about +2% energy error. P2 and P3 are almost the same.",
      f"4. **W1 is not reliable.** It ignores weather, and its error flips sign with climate (with C2/C3): {S['w1']} (synthetic) against "
      f"{N['w1']} (NYC). W2/W3 are within {S['w23']} / {N['w23']}. W3 with P2/P3 is closest in NYC ({N['w3best']}).",
      f"5. **The fan decision is as large as the biggest modelling error.** Choosing the tower approach every hour changes energy by "
      f"{S['dE']:+.1f}%, water by **{S['dW']:+.1f}%** and cost by {S['dC']:+.2f}% (synthetic); NYC: {N['dE']:+.1f}%, "
      f"{N['dW']:+.1f}%, {N['dC']:+.2f}%. The cost saving exceeds every combination's regret on the synthetic days, and is "
      f"{'above' if -N['dC'] > N['p1'].max() else 'below'} P1's regret in NYC ({-N['dC']:.2f}% vs {N['p1'].min():.2f}–{N['p1'].max():.2f}%).",
      "   - **What it picks.** Warmer water and less fan, in "
      f"{int((S['ta'] < -4).sum())} of {int((S['ta'] <= 0).sum())} chiller hours and {int((S['ta'] > 4).sum())} of "
      f"{int((S['ta'] > 0).sum())} free-cooling hours (synthetic); {int((N['ta'] < -4).sum())} of {int((N['ta'] <= 0).sum())} and "
      f"{int((N['ta'] > 4).sum())} of {int((N['ta'] > 0).sum())} (NYC). It never picks colder water (below 4 K): "
      f"{int((np.abs(S['ta'][S['ta'] != 0]) < 4).sum() + (np.abs(N['ta'][N['ta'] != 0]) < 4).sum())} hours. "
      "It trades a little electricity for water.",
      f"6. **W4 (real-data model with fan speed) changes the water level and the size of the fan saving, not the decisions.** "
      f"P3-W4-C3 predicts {pct(S['w4']['g'].W, S['refW']):+.1f}% / {pct(N['w4']['g'].W, N['refW']):+.1f}% water vs W0 "
      f"(W3: {pct(S['w3'], S['refW']):+.1f}% / {pct(N['w3'], N['refW']):+.1f}%). With the fan decision it picks colder water than W0 in "
      f"{S['w4']['colder']} / {N['w4']['colder']} of {S['w4']['n']} hours, and predicts a water saving of only {S['w4']['own']:+.1f}% / "
      f"{N['w4']['own']:+.1f}% (W0: {S['w4']['dWj0']:+.1f}% / {N['w4']['dWj0']:+.1f}%). Scored with W0, its choices save the same "
      f"({S['w4']['dWj']:+.1f}% / {N['w4']['dWj']:+.1f}%), with regret ≤ {max(S['w4']['g'].regret, N['w4']['g'].regret, S['w4']['gj'].regret, N['w4']['gj'].regret):.2f}%: "
      "cost is flat across approaches. (Synthetic / NYC.)\n",
      "## Final quantities\n", "![Totals heatmaps](../../Combos_figs/totals_heatmaps.png)\n",
      "*Rows: P×C. Columns: W. Left and middle: prediction error (red = over-predicts, blue = under). Right: regret.*\n",
      "- **Energy error** depends on C and P, not W: each row is nearly constant across the W columns.",
      "- **Water error** is dominated by W1 (the W1 column). C1 adds an over-prediction on top: its constant COP and missing free "
      "cooling put more compressor heat into the tower.",
      "- **Regret** follows P: the P1 rows are darkest, most of all in NYC.\n",
      "## Over time\n", "![Synthetic hourly](../../Combos_figs/time_syn.png)\n", "![NYC hourly](../../Combos_figs/time_nyc.png)\n",
      "*Each panel varies one layer around the reference. Dashed lines are the new pieces.*\n",
      "- **Vary P:** P1 predicts more power at high load, and it moves work to different hours (the sharp dips in NYC). "
      "That different schedule is where its regret comes from.",
      "- **Vary W:** facility power is the same for every W, since water doesn't feed back into power. W1's water is nearly flat: it misses "
      "the hot-dry peaks and the cold-day lows that W0, W2 and W3 show. W4 (dashed) follows W0's shape about 7% lower.",
      f"- **Vary C:** C1 sits 150–250 kW too high and misses the free-cooling dips on the mild and cold days. The fan decision cuts the "
      f"hot-dry afternoon water peak by {-pct(pk1, pk0):.0f}% ({pk0:.1f} → {pk1:.1f} m³/h), with facility power almost unchanged.\n"]
A, B = S["w4"], N["w4"]
md += ["## W4 inside the simulation\n",
       "W4 now runs as P1–P3 × W4 × C3, with and without the fan decision. The earlier after-the-fact numbers are kept for comparison.\n",
       "| | Synthetic | NYC |", "|---|---:|---:|",
       f"| After the fact on W0's states, raw (earlier) | {pct(A['raw'], S['refW']):+.1f}% | {pct(B['raw'], N['refW']):+.1f}% |",
       f"| After the fact, ÷1.119 (evaporation basis) | {pct(A['post'], S['refW']):+.1f}% | {pct(B['post'], N['refW']):+.1f}% |",
       f"| **In the optimizer:** P3-W4-C3 predicted water vs P3-W0-C3 | {pct(A['g'].W, S['refW']):+.1f}% | {pct(B['g'].W, N['refW']):+.1f}% |",
       f"| Water bias vs W0 scoring of its own schedule | {A['g'].Wbias:+.1f}% | {B['g'].Wbias:+.1f}% |",
       f"| Energy bias | {A['g'].Ebias:+.1f}% | {B['g'].Ebias:+.1f}% |",
       f"| Regret | {A['g'].regret:.2f}% | {B['g'].regret:.2f}% |",
       f"| Hours with the same HX on/off as W0 | {100*A['hx']:.0f}% | {100*B['hx']:.0f}% |",
       f"| Hours with the same workload schedule as W0 | {100*A['sched']:.0f}% | {100*B['sched']:.0f}% |",
       f"| **Fan decision:** hours with the same approach as W0 | {100*A['app']:.0f}% | {100*B['app']:.0f}% |",
       f"| Fan decision: real water change of W4's choices (W0 physics) | {A['dWj']:+.1f}% | {B['dWj']:+.1f}% |",
       f"| Fan decision: W0's own water change | {A['dWj0']:+.1f}% | {B['dWj0']:+.1f}% |",
       f"| Fan decision: water change W4 itself predicts | {A['own']:+.1f}% | {B['own']:+.1f}% |",
       f"| Fan decision: hours where W4 picks colder water than W0 | {A['colder']} of {A['n']} | {B['colder']} of {B['n']} |",
       f"| Fan decision: W4 regret vs W0 + fan decision | {A['gj'].regret:.2f}% | {B['gj'].regret:.2f}% |",
       "",
       f"- **After the fact vs in the optimizer:** the earlier +4% was on total-loss basis. On the evaporation basis (÷1.119) W4 is "
       f"{pct(A['post'], S['refW']):+.1f}% / {pct(B['post'], N['refW']):+.1f}% on W0's own states. Letting W4 choose its own schedule and "
       f"HX hours moves that by only {pct(A['g'].W, S['refW']) - pct(A['post'], S['refW']):+.1f} / "
       f"{pct(B['g'].W, N['refW']) - pct(B['post'], N['refW']):+.1f} points.",
       "- **Why the fan choices differ.** W4's fan term (−0.280 + 0.0592·D L/kWh per unit fan) grows with dryness D and is "
       "negative when D < 4.7 K: in humid air, more fan means *less* water per kWh. So W4 sees less to gain from warm water, and in "
       "humid hours sometimes picks 2–3 K. W0 never goes below 4 K.",
       "- **What \"real\" means here:** it uses W0 physics, so regret measures whether W4's decisions are good if W0 is right. "
       "It does not measure W4's accuracy, which only the pilot data test (6.0 vs 9.5 L/h for W3 on an independent campaign).\n"]
for name, (g, ref, jref, hr, w4, extra, r4, j4) in rows.items():
    md += [f"\n## Table: {name}\n", "| Combo | Energy (MWh) | Water (m³) | Cost ($) | PUE | Energy bias | Water bias | Regret | Feasible |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for c, r_ in g.iterrows():
        md.append(f"| {'**'+c+'**' if c == REF else c} | {r_.E:.1f} | {r_.W:.1f} | {r_.C:,.0f} | {r_.PUE:.3f} | {r_.Ebias:+.1f}% | "
                  f"{r_.Wbias:+.1f}% | {r_.regret:.2f}% | {'yes' if r_.feas else 'no'} |")
    for c, r_ in extra.iterrows():
        md.append(f"| *{c}* | {r_.E:.1f} | {r_.W:.1f} | {'' if np.isnan(r_.C) else f'{r_.C:,.0f}'} | "
                  f"{'' if np.isnan(r_.PUE) else f'{r_.PUE:.3f}'} | | | | |")
md += ["\n## Notes and caveats\n",
       "- **Illustrative inputs.** The synthetic days are designed profiles, NYC is one week in May, and equipment curves are assumed. "
       "Read the directions and relative sizes, not the absolute values.",
       "- **Real values depend on the reference.** Bias and regret are measured against P3-W0-C3. If the reference is wrong, these numbers inherit its error.",
       "- **The fan decision's water saving rests on W0's dryness effect.** Pilot data confirm the direction (water per kWh rises with fan speed), "
       "but not the size at data-center water temperatures. Approaches are capped at 32 °C condenser water.",
       "- **W4 needs care.**",
       "  - It is fitted on total measured water loss (about 1.12× evaporation, likely drift and blowdown). In the simulation it is divided by 1.119, the pilot's measured-loss / Braun-evaporation ratio.",
       "  - It assumes the fan frequency fraction equals C3's airflow fraction. At the pilot they differ: about 0.6 airflow at half frequency.",
       "  - It is fitted on a different, smaller tower.",
       "  - Its result tables are W0-scored: \"real\" water and regret use W0 physics, so they test W4's decisions, not its accuracy.",
       "- **Documentation.** Model equations: [Chiller to Flow to Heat to Power](../Chiller%20to%20Flow%20to%20Heat%20to%20Power.md); earlier results: "
       "[Tower-Only Cooling - Results](../Tower-Only%20Cooling%20-%20Results.md)."]
(Path("my_docs_md/Results") / "model_combinations.md").write_text("\n".join(md) + "\n")
print("\n".join(md[:60]))
