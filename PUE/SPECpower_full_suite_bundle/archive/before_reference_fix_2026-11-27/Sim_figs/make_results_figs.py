"""Figures for the iteration-2 results section (run from the project root after cooling_sim.py and --real --sweep).
sensitivity.png: physics-only vs re-optimized change per assumption (synthetic days).
feasibility_regret.png: one layer simplified at a time, NYC sweep (75 scenario-days)."""
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

OUT = Path("Sim_figs"); C1, C2, C3 = "#2a78d6", "#eb6834", "#eda100"   # categorical slots 1-3 (fixed order)
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": .25,
                     "axes.axisbelow": True, "font.size": 9})

# (1) Sensitivity: mean over the synthetic days, whisker = min-max over days.
S = pd.read_csv(OUT / "cooling_sim_scenarios.csv"); base = S[S.scenario == "base"].set_index("day")
order = ["tower fan always 100%", "COP -10%", "COP +10%", "pump dp ~ flow^2", "min flow 40%",
         "GPU node / GPU 1.3", "GPU node / GPU 1.7", "GPU node 1.3, plant fixed", "GPU node 1.7, plant fixed",
         "network+storage 5%", "network+storage 10%", "hall fans -30%", "hall fans +30%"]
pct = lambda g, c, cb: 100 * (g.set_index("day")[c] / base[cb] - 1)
fig, axes = plt.subplots(1, 2, figsize=(11, 5.6), sharey=True)
y = np.arange(len(order))[::-1]
for ax, (fixed, reopt, title) in zip(axes, [("E_fac_fixed", "E_fac", "Facility energy (% change vs base)"),
                                            ("V_cons_fixed", "V_cons", "Water consumed (% change vs base)")]):
    for k, (col, lab, c, dy) in enumerate([(fixed, "physics only (base schedule)", C1, .18),
                                           (reopt, "re-optimized schedule", C2, -.18)]):
        v = [pct(S[S.scenario == sc], col, reopt) for sc in order]
        m, lo, hi = np.array([x.mean() for x in v]), np.array([x.min() for x in v]), np.array([x.max() for x in v])
        ax.barh(y + dy, m, height=.34, color=c, label=lab)
        ax.errorbar(m, y + dy, xerr=[m - lo, hi - m], fmt="none", ecolor="#555", lw=.8, capsize=2)
    ax.axvline(0, color="#333", lw=.8); ax.set_title(title, loc="left")
axes[0].set_yticks(y, order); axes[0].legend(loc="lower left", fontsize=8, frameon=False)
fig.suptitle(f"Sensitivity, synthetic days: bar = mean of {base.index.nunique()} days, whisker = range", x=.01, ha="left", fontsize=10)
fig.tight_layout(); fig.savefig(OUT / "sensitivity.png", dpi=140); plt.close(fig)

# (2) Feasibility and regret, one layer simplified at a time (NYC sweep).
# one layer simplified at a time, rebuilt from the sweep (solved = plan found; feasible = within limits under P3-W0-C3)
W = pd.read_csv(OUT / "test/sweep.csv"); rows = []
for c in ["P1-W0-C3", "P2-W0-C3", "P3-W1-C3", "P3-W3-C3", "P3-W0-C1", "P3-W0-C2"]:
    w = W[W.combo == c]; N = len(w); sol = w[w.solved]; r = sol[sol.feasible].regret_pct
    rf = sol[sol.feasible_fixed].regret_fixed_pct          # complete decisions: the combo's own HX choice kept
    rows.append(dict(data=f"NYC sweep ({N} days-scenarios)", combo=c, no_plan=f"{(~w.solved).sum()}/{N}",
                     infeasible=f"{(~sol.feasible).sum()}/{len(sol)}", regret_med=round(r.median(), 2), regret_max=round(r.max(), 2),
                     infeasible_fixed=f"{(~sol.feasible_fixed).sum()}/{len(sol)}",
                     regret_fixed_med=round(rf.median(), 2), regret_fixed_max=round(rf.max(), 2)))
F = pd.DataFrame(rows); F.to_csv(OUT / "test/feasibility_regret_one_at_a_time.csv", index=False)
n = lambda s, i: int(s.split("/")[i])
F["no_plan"] = F.no_plan.map(lambda s: n(s, 0)); F["total"] = F.infeasible.map(lambda s: n(s, 1)) + F.no_plan
F["infeas"] = F.infeasible.map(lambda s: n(s, 0)); F["ok"] = F.total - F.no_plan - F.infeas
F = F.iloc[::-1]
fig, ax = plt.subplots(1, 2, figsize=(11, 3.8), sharey=True)
left = np.zeros(len(F))
for col, lab, c in [("ok", "feasible", C1), ("infeas", "infeasible under reference (breaks limits)", C2),
                    ("no_plan", "no plan found", C3)]:
    ax[0].barh(F.combo, F[col], left=left, color=c, label=lab, edgecolor="white", linewidth=1); left += F[col].values
for yy, (a, b) in enumerate(zip(F.infeas, F.no_plan)):
    if a: ax[0].text(F.total.iloc[yy] + 1, yy, f"{a} infeasible", va="center", fontsize=8)
    if b: ax[0].text(F.total.iloc[yy] + 1, yy, f"{b} no plan", va="center", fontsize=8)
ax[0].set_xlim(0, 95); ax[0].set_title("Schedules (of 75 scenario-days)", loc="left")
ax[0].legend(loc="lower center", bbox_to_anchor=(.5, -.28), ncol=3, fontsize=8, frameon=False)
ax[1].scatter(F.regret_med, F.combo, color=C1, s=36, label="median", zorder=3)
ax[1].scatter(F.regret_max, F.combo, color=C2, s=36, marker="D", label="max", zorder=3)
ax[1].set_title("Regret, feasible schedules only (%)", loc="left"); ax[1].legend(fontsize=8, frameon=False)
fig.tight_layout(); fig.savefig(OUT / "feasibility_regret.png", dpi=140); plt.close(fig)
# (3) All 36 combinations: NYC two-plant sweep and the 10 tower-only days, both evaluations
def by_combo(W, solved=True):
    out = []
    for c, w in W.groupby("combo"):
        sol = w[w.solved] if solved else w
        out.append(dict(combo=c, cases=len(w), no_plan=int((~w.solved).sum()) if solved else 0,
                        infeasible=int((~sol.feasible).sum()), regret_med=sol[sol.feasible].regret_pct.median(),
                        regret_max=sol[sol.feasible].regret_pct.max(), infeasible_fixed=int((~sol.feasible_fixed).sum()),
                        regret_fixed_med=sol[sol.feasible_fixed].regret_fixed_pct.median(),
                        regret_fixed_max=sol[sol.feasible_fixed].regret_fixed_pct.max()))
    return pd.DataFrame(out).round(3)
by_combo(W).to_csv(OUT / "test/sweep_by_combo.csv", index=False)
T = pd.concat([pd.read_csv(p) for p in (OUT / "tower_only/cooling_sim_totals.csv", OUT / "test/tower_only/cooling_sim_totals.csv")])
by_combo(T, solved=False).to_csv(OUT / "tower_only/by_combo_10days.csv", index=False)
print("wrote", OUT / "sensitivity.png", OUT / "feasibility_regret.png", OUT / "test/sweep_by_combo.csv", OUT / "tower_only/by_combo_10days.csv")
