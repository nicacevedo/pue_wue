"""Decision ablation: how much each decision moves the electricity-cost vs water frontier (reference P3-W0-C3).
Each curve removes ONE decision from the full set and re-optimizes J(lam) (same weights as tradeoff.py), plus the
base-tariff point (min E + 13.5 $/m3 x W).
  Tower-only (decisions: CPU batch, GPU training, free cooling, fan/approach):
    all decisions | no fan decision (approach 4 K) | free cooling always on (where it can help) | free cooling off |
    training as soon as possible (h 0-19) | training as late as possible (h 4-23)
  Two-plant (tower + dry plant; adds the tower share):  all decisions | tower share fixed at 0.5 (capacity split)
Run from SPECpower_full_suite_bundle:  python Tradeoff_figs/ablation.py run syn|nyc tower|two   then   ... plot"""
import os, sys, itertools
from pathlib import Path
sys.path.insert(0, os.getcwd())
import numpy as np, pandas as pd

OUT = Path("Tradeoff_figs"); LAMS = [0, .1, .25, .5, .75, .9, 1]; EPS = 1e-4
TARIFF = 2.0 * 4 / 3 + 2.5 / 3 + 10.                              # $/m3 consumed, base runs
SETS = {"syn": ("Synthetic (5 days)", []), "nyc": ("NYC May 13-17 2024", ["--real"])}
REF = (3, 0, 3)
TOWER = {"all decisions": ([], {}), "no fan decision (approach 4 K)": (None, {}),
         "free cooling always on": ([], {"HX_FORCE": True}), "free cooling off": ([], {"HX_FORCE": False}),
         "training as soon as possible": ([], {"train": "asap"}), "training as late as possible": ([], {"train": "alap"})}
TWO = {"all decisions (two-plant)": {}, "tower share fixed at 0.5": {"share": .5}}

def model(argv, joint=True, **kw):
    sys.argv = ["cooling_sim.py"] + argv + (["--joint-tower"] if joint else [])
    src = open("cooling_sim.py").read(); ns = {"__name__": "cooling_sim"}
    exec(src[:src.index("# Simulate and store results")], ns); ns["C_WD"] = ns["C_DIS"] = 0.
    if "HX_FORCE" in kw: ns["HX_FORCE"] = kw["HX_FORCE"]
    if kw.get("train"):                                            # training forced to fixed hours (cumulative done)
        t = np.arange(1, 25); cum = np.minimum(t, 20) if kw["train"] == "asap" else np.maximum(t - 4, 0)
        ns["LO_T"], ns["HI_T"] = cum, cum
    if "share" in kw:
        ns["SPLIT"] = np.array([kw["share"]]); ns["sg"] = ns["SPLIT"][None, None, None, :]
    return ns

def run_one(ns, day, aE, aW):
    tdb, twb = ns["use"](day); price = ns["DAYS"][day][2]; ns["PRICE"] = aE * price
    sol = ns["solve"](*REF, tdb, twb, aW)
    if sol is None: return dict(feas=False)
    x, g, sp = sol; f = ns["flows"](x, g, sp, *REF, tdb, twb, aW)
    return dict(E=(price * f["P_fac"]).sum(), W=f["V_cons"].sum(), MWh=f["P_fac"].sum() / 1e3,
                h_hx=int((f["tower_app"] > 0).sum()), share=float((sp * f["P_IT"]).sum() / f["P_IT"].sum()),
                feas=bool(((f["P_fac"] <= ns["P_DC_MAX"] + 1e-6) & f["ok"]).all()))

def weights(lam, N):
    lam = min(max(lam, EPS), 1 - EPS); return lam / (N[1] - N[0]), (1 - lam) / (N[3] - N[2])

if sys.argv[1] == "run":
    key, which = sys.argv[2], sys.argv[3]; name, argv = SETS[key]
    if which == "tower":
        t = pd.read_csv(OUT / f"tradeoff_{key}.csv").iloc[0]; N = (t.Estar, t.EN, t.Wstar, t.WN)   # same as tradeoff.py
        variants = {v: model(argv + ["--tower-only"], joint=extra is not None, **kw) for v, (extra, kw) in TOWER.items()}
    else:
        variants = {v: model(argv, **kw) for v, kw in TWO.items()}
        full = variants["all decisions (two-plant)"]; days = list(full["DAYS"])
        d0 = [run_one(full, d, 1., 0.) for d in days]; s = sum(o["E"] for o in d0) / sum(o["W"] for o in d0)
        e1 = [run_one(full, d, 1., EPS * s) for d in days]; w1 = [run_one(full, d, EPS, s) for d in days]
        N = (sum(o["E"] for o in e1), sum(o["E"] for o in w1), sum(o["W"] for o in w1), sum(o["W"] for o in e1))
    rows = []
    for v, ns in variants.items():
        for lam, d in itertools.product(LAMS + ["tariff"], list(ns["DAYS"])):
            aE, aW = (1., TARIFF) if lam == "tariff" else weights(lam, N)
            rows.append(dict(dataset=name, setup=which, variant=v, lam=lam, day=d, Es=N[0], EN=N[1], Ws=N[2], WN=N[3],
                             **run_one(ns, d, aE, aW)))
            print(key, which, v, lam, d, flush=True)
    pd.DataFrame(rows).to_csv(OUT / f"ablation_{key}_{which}.csv", index=False); sys.exit()

# ------------------------------------------------------------------ plot + report ------------------------------------------
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
INK, INK2, GRID, AXIS, BASE = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#8a8a8a"
SER = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#6a4ce2"]
plt.rcParams.update({"font.size": 9, "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 9.5, "axes.titlecolor": INK})
D = pd.concat([pd.read_csv(p) for p in sorted(OUT.glob("ablation_*_*.csv"))])
A = D.groupby(["dataset", "setup", "variant", "lam"]).agg(E=("E", "sum"), W=("W", "sum"), MWh=("MWh", "sum"),
        h_hx=("h_hx", "sum"), share=("share", "mean"), feas=("feas", "all"), Es=("Es", "first"), EN=("EN", "first"),
        Ws=("Ws", "first"), WN=("WN", "first")).reset_index()
A["Eh"], A["Wh"] = (A.E - A.Es) / (A.EN - A.Es), (A.W - A.Ws) / (A.WN - A.Ws)
A["C"] = A.E + TARIFF * A.W                                       # $ at the base tariff
FULL = {"tower": "all decisions", "two": "all decisions (two-plant)"}
SHORT = {"no fan decision (approach 4 K)": "Fan fixed: 4 K approach", "free cooling always on": "Free cooling fixed: always on",
         "free cooling off": "Free cooling fixed: off", "training as soon as possible": "Training fixed: hours 0–19",
         "training as late as possible": "Training fixed: hours 4–23", "tower share fixed at 0.5": "Tower share fixed: 0.5 (two-plant)"}
ABL = [("tower", v) for v in list(TOWER)[1:]] + [("two", "tower share fixed at 0.5")]
names = [v[0] for v in SETS.values()]
get = lambda nm, st, v: A[(A.dataset == nm) & (A.setup == st) & (A.variant == v)]

fig, ax = plt.subplots(2, len(ABL), figsize=(17, 6.4))
rows = []
for i, nm in enumerate(names):
    for j, (st, v) in enumerate(ABL):
        a, base, ab = ax[i, j], get(nm, st, FULL[st]), get(nm, st, v)
        for sub, col, lab, lw in ((base, BASE, FULL[st], 2.6), (ab, SER[j], "without: " + v, 1.8)):
            c = sub[sub.lam != "tariff"].assign(l=lambda d: d.lam.astype(float)).sort_values("l")
            a.plot(c.E / 1e3, c.W, color=col, lw=lw, marker="o", ms=3.5, label=lab)
            t = sub[sub.lam == "tariff"].iloc[0]
            a.plot(t.E / 1e3, t.W, marker="D", ms=7, color=col, mec="white", mew=1.2, ls="none")
        b0, b1 = base[base.lam == "tariff"].iloc[0], ab[ab.lam == "tariff"].iloc[0]
        L = []
        for l in LAMS:
            x0, x1 = base[base.lam == str(l)].iloc[0], ab[ab.lam == str(l)].iloc[0]
            L.append(100 * (l * (x1.Eh - x0.Eh) + (1 - l) * (x1.Wh - x0.Wh)))
        rows.append(dict(dataset=nm, decision=v, setup=st, dC=b1.C - b0.C, dCp=100 * (b1.C / b0.C - 1),
                         dE=b1.E - b0.E, dEp=100 * (b1.E / b0.E - 1), dW=b1.W - b0.W, dWp=100 * (b1.W / b0.W - 1),
                         loss=np.mean(L), lossmax=np.max(L), feas=bool(ab.feas.all())))
        a.set_title(SHORT[v] if i == 0 else "", loc="left")
        a.text(.98, .97, f"at tariff: {b1.C - b0.C:+,.0f} $\n({b1.E - b0.E:+,.0f} $ elec., {b1.W - b0.W:+.1f} m³)",
               transform=a.transAxes, ha="right", va="top", fontsize=7.5, color=INK)
        a.grid(color=GRID, lw=.6)
        if j == 0: a.set_ylabel(f"{nm}\nWater consumed (m³)")
        if i == 1: a.set_xlabel("Electricity cost (k$)")
fig.legend(handles=[plt.Line2D([], [], color=BASE, lw=2.6, marker="o", ms=3.5, label="all decisions (reference)"),
                    plt.Line2D([], [], color=INK2, lw=1.8, marker="o", ms=3.5, label="that decision fixed (colour per panel)"),
                    plt.Line2D([], [], color=INK2, marker="D", ls="none", ms=7, label=f"base tariff point (${TARIFF:.1f}/m³)")],
           loc="lower center", ncol=3, frameon=False, fontsize=8.5)
fig.tight_layout(rect=(0, .05, 1, 1)); fig.savefig(OUT / "ablation.png", dpi=150); plt.close(fig)
T = pd.DataFrame(rows); T.to_csv(OUT / "ablation_summary.csv", index=False)

# report section inserted into my_docs_md/Results/power_water_tradeoff.md by tradeoff.py (replaced on rerun)
md = ["## Which decisions matter (ablation)\n",
      "Reference P3-W0-C3. Each curve removes **one** decision and re-optimizes. Gray: all decisions; colour: without that "
      "decision. Diamond: the base-tariff optimum (min electricity cost + \\$13.5/m³ × water).",
      "- **What each removal means.**",
      "  - Fan decision: approach fixed at 4 K.",
      "  - Free cooling always on: on in every hour where it can physically help.",
      "  - Training: the 20 job-hours fixed at the earliest (hours 0–19) or latest (hours 4–23) slot.",
      "  - Tower share: needs the two-plant setup (tower + dry plant, full facility boundary), compared with its own all-decisions curve.\n",
      "![Ablation](../../Tradeoff_figs/ablation.png)\n",
      "| Dataset | Decision fixed | Total cost at tariff Δ (\\$) | Electricity Δ (\\$) | Water Δ (m³) | Feasible |",
      "|---|---|---:|---:|---:|---|"]
for nm in names:
    for _, r in T[T.dataset == nm].sort_values("dC", ascending=False).iterrows():
        md.append(f"| {nm} | {SHORT[r.decision]} | {r.dC:+,.0f} ({r.dCp:+.2f}%) | {r.dE:+,.0f} ({r.dEp:+.2f}%) | {r.dW:+.1f} ({r.dWp:+.1f}%) | "
                  f"{'yes' if r.feas else 'no'} |")
g = lambda nm, d: T[(T.dataset == nm) & (T.decision == d)].iloc[0]
S_, N_ = names
tr = lambda nm, d: g(nm, d)
md += ["", "**What each decision is worth** (change in total cost at the base tariff when it is fixed; synthetic / NYC):\n",
       f"1. **Free cooling on/off is not a real decision here.** Always on, wherever it can physically help, is optimal at every λ "
       f"(zero loss). Turning it off costs {tr(S_, 'free cooling off').dC:+,.0f} / {tr(N_, 'free cooling off').dC:+,.0f} \\$.",
       f"2. **Training timing is the largest electricity lever.** Fixing it costs {tr(S_, 'training as soon as possible').dC:+,.0f} to "
       f"{tr(S_, 'training as late as possible').dC:+,.0f} \\$ ({tr(S_, 'training as soon as possible').dCp:+.1f}% to {tr(S_, 'training as late as possible').dCp:+.1f}%) / "
       f"{tr(N_, 'training as soon as possible').dC:+,.0f} to {tr(N_, 'training as late as possible').dC:+,.0f} \\$, almost all of it electricity: "
       "the optimizer moves the 20 training hours away from high-price hours.",
       f"3. **Tower share is the largest water lever** (two-plant setup). Fixing it at 0.5 adds {tr(S_, 'tower share fixed at 0.5').dW:+.0f} / "
       f"{tr(N_, 'tower share fixed at 0.5').dW:+.0f} m³ ({tr(S_, 'tower share fixed at 0.5').dWp:+.0f}% / {tr(N_, 'tower share fixed at 0.5').dWp:+.0f}%) "
       f"while saving a little electricity ({tr(S_, 'tower share fixed at 0.5').dE:+,.0f} / {tr(N_, 'tower share fixed at 0.5').dE:+,.0f} \\$). "
       "Sending heat to the dry plant when water is valued is what the optimizer uses most.",
       f"4. **The fan decision is the water lever inside the tower.** Fixing it adds {tr(S_, 'no fan decision (approach 4 K)').dW:+.1f} / "
       f"{tr(N_, 'no fan decision (approach 4 K)').dW:+.1f} m³ ({tr(S_, 'no fan decision (approach 4 K)').dWp:+.1f}% / {tr(N_, 'no fan decision (approach 4 K)').dWp:+.1f}%) "
       f"for {tr(S_, 'no fan decision (approach 4 K)').dC:+,.0f} / {tr(N_, 'no fan decision (approach 4 K)').dC:+,.0f} \\$.",
       "5. **Summary of the levers.** Workload timing mainly saves electricity; tower share and fan setting mainly save water. "
       "Free cooling should simply run whenever it can.",
       "- **Caveats.**",
       "  - Tower-share results use the two-plant setup (full facility boundary, 50/50 capacity), so compare them within their own panel.",
       "  - CPU batch timing, the other workload decision, was not fixed separately.",
       "  - All outcomes use W0 physics."]
(OUT / "ablation_section.md").write_text("\n".join(md) + "\n")
print("\n".join(md))
