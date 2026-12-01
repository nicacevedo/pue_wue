"""Slide figures for the J-WAFS talk, drawn from the Nov 27 simulation outputs (no new simulation).
Run from anywhere:  python figs/make_figs.py
Inputs (SPECpower_full_suite_bundle/):
  analysis_plots/p2_feasibility_hourly.csv   one NYC sweep case (May 15, 75% wet capacity, $0.06/kWh adder)
  Sim_figs/cooling_sim_frontier.csv          two-plant synthetic days, jobs fixed, water value sweep
  Robustness_figs/R8_water_margin.csv        hard daily water budget with planning margins (R8a)
"""
from pathlib import Path
import pandas as pd, matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
SIM = HERE.parents[1] / "SPECpower_full_suite_bundle"
plt.rcParams.update({"font.size": 13, "axes.spines.top": False, "axes.spines.right": False,
                     "font.family": "Arial", "axes.titlesize": 13})
MODEL, REF, GRAY = "#2b5b84", "#c4512b", "0.35"


def save(fig, name):
    fig.tight_layout(); fig.savefig(HERE / name, dpi=220); plt.close(fig); print("wrote", name)


def p2_headroom():
    """Slide 8: the P2 plan as the model sees it vs the same plan scored by the reference (dry plant)."""
    d = pd.read_csv(SIM / "analysis_plots/p2_feasibility_hourly.csv")
    g = d[d.model == "P2"].sort_values("hour")
    h, cap = g.hour, g.dry_capacity.iloc[0]
    pm, pr = 100 * g.dry_model / cap, 100 * g.dry_reference / cap
    over = g.dry_reference > g.dry_capacity + 1e-6
    plt.rcParams.update({"font.size": 15})
    fig, ax = plt.subplots(figsize=(6.2, 3.9))
    ax.axhline(100, color="black", lw=1.2, ls="--")
    ax.text(23.4, 100.25, "capacity", ha="right", va="bottom", fontsize=14)
    ax.fill_between(h, 100, pr, where=pr > 100, color=REF, alpha=.25, step="mid", lw=0)
    ax.step(h, pm, where="mid", color=MODEL, lw=2, label="Predicted by P2")
    ax.step(h, pr, where="mid", color=REF, lw=2, label="Reference")
    ax.set(xlim=(-.5, 23.5), ylim=(76, 103), xticks=range(0, 24, 6), xlabel="Hour of day",
           ylabel="Dry cooling load (% cap.)")
    ax.set_title(f"Same plan: over capacity in {int(over.sum())} of 24 hours", loc="left", fontsize=15)
    ax.legend(loc="lower left", bbox_to_anchor=(0.475, 0.04), fontsize=13.5, frameon=False, handlelength=1.2)
    save(fig, "p2_headroom.png"); plt.rcParams.update({"font.size": 13})


def response_curves():
    """Backup: extra electricity vs tower water saved as the water value rises $0 -> $50/m3 (reference P3-W0-C3)."""
    d = pd.read_csv(SIM / "Sim_figs/cooling_sim_frontier.csv")
    d = d[(d.combo == "P3-W0-C3") & (d.scarcity <= 50)]
    fig, ax = plt.subplots(figsize=(7.2, 4.3))
    rows = []
    for day, g in d.groupby("day", sort=False):
        g = g.sort_values("scarcity"); b = g.iloc[0]
        dW, dE = b.real_V_cons - g.real_V_cons, g.real_E_fac - b.real_E_fac
        if dW.max() <= 0: continue                                     # cold day: no change
        slope = 1000 * dE.iloc[-1] / dW.iloc[-1]; cut = 100 * dW.iloc[-1] / b.real_V_cons
        rows.append((day, cut, slope))
        ax.plot(dW, dE, marker="o", ms=3, lw=2, label=f"{day}: −{cut:.0f}% water, {slope:.0f} kWh/m³")
    ax.set(xlabel="Tower water saved (m³/day)", ylabel="Extra electricity (MWh/day)", xlim=(0, 42), ylim=(0, 3.2))
    ax.set_title("Water value \\$0 → \\$50/m³; labels at \\$50 (cold day: no change)", loc="left", fontsize=12)
    ax.legend(loc="upper left", frameon=False, fontsize=11); ax.grid(alpha=.3)
    save(fig, "response_curves.png")
    for r in rows: print("   %-10s cut %.0f%%  %.0f kWh/m3" % r)


def water_margins():
    """Backup: share of plans that break a hard daily water budget vs the planning margin (R8a, P3-Wj-C3)."""
    w = pd.read_csv(SIM / "Robustness_figs/R8_water_margin.csv")
    w = w[w.planned]
    lab = {"P3-W1-C3": "W1 heat only", "P3-W2-C3": "W2 + weather", "P3-W3-C3": "W3 heat × weather"}
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    for (combo, name), ls in zip(lab.items(), ("-", "--", "-.")):
        g = w[w.combo == combo].groupby("margin").within_budget.apply(lambda v: 100 * (1 - v.astype(bool).mean()))
        ax.plot(100 * g.index, g.values, ls=ls, marker="o", ms=4, lw=2, label=name)
        print("   %-18s" % name, " ".join(f"{100*m:g}%:{v:.0f}" for m, v in g.items()))
    ax.set(xlabel="Planning margin m (plan to (1 − m) × cap), %", ylabel="Plans over the cap (%)",
           ylim=(-3, 75), xlim=(-.5, 20.5), xticks=[0, 5, 10, 15, 20])
    ax.set_title("10 days × 4 caps (60–90% of uncapped use); scored by the reference", loc="left", fontsize=12)
    ax.legend(frameon=False); ax.grid(alpha=.3)
    save(fig, "water_margins.png")


def weather():
    """Backup: hourly facility power and water, baseline vs temperature shifts (Reference_sensitivity/hourly.csv)."""
    d = pd.read_csv(SIM / "Reference_sensitivity/hourly.csv")
    sc = [("−7 °C", "-7 °C", "#1f5fa8", "--"), ("−3 °C", "-3 °C", "#6aa0d8", ":"), ("Baseline", "Base", "black", "-"),
          ("+3 °C", "+3 °C", "#e08a6b", ":"), ("+7 °C", "+7 °C", "#b23a2e", "--")]
    fig, ax = plt.subplots(2, 1, figsize=(7.4, 5.0), sharex=True)
    for lab, key, col, ls in sc:
        g = d[d.scenario == key].sort_values("hour")
        ax[0].plot(g.hour, g.P_fac / 1e3, color=col, ls=ls, lw=2.2 if key == "Base" else 1.8, label=lab)
        ax[1].plot(g.hour, g.water, color=col, ls=ls, lw=2.2 if key == "Base" else 1.8)
    ax[0].set(ylabel="Facility power (MW)"); ax[1].set(ylabel="Water consumed (m³/h)", xlabel="Hour of day", xticks=range(0, 24, 6))
    ax[0].legend(ncol=5, frameon=False, fontsize=11, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    for a in ax: a.grid(alpha=.3)
    save(fig, "weather.png")


def combos():
    """Backup: 36 combinations, two-plant NYC sweep (Sim_figs/test/sweep_by_combo.csv)."""
    import numpy as np
    d = pd.read_csv(SIM / "Sim_figs/test/sweep_by_combo.csv")
    d = d[~d.combo.str.contains("W4")]
    d["P"], d["W"], d["C"] = d.combo.str[:2], d.combo.str[3:5], d.combo.str[6:]
    Ps, Ws, Cs = ["P1", "P2", "P3"], ["W0", "W1", "W2", "W3"], ["C1", "C2", "C3"]
    fig, ax = plt.subplots(2, 3, figsize=(11.5, 5.6), sharey=True)
    for j, c in enumerate(Cs):
        g = d[d.C == c].set_index(["P", "W"])
        fail = np.array([[g.loc[(pp, w), "infeasible"] + g.loc[(pp, w), "no_plan"] for w in Ws] for pp in Ps], float)
        reg = np.array([[g.loc[(pp, w), "regret_fixed_max"] for w in Ws] for pp in Ps], float)
        for i, (M, cmap, vmax, fmt) in enumerate(((fail, "Reds", 75, "{:.0f}"), (reg, "Blues", 13, "{:.2f}"))):
            a = ax[i, j]; a.imshow(M, cmap=cmap, vmin=0, vmax=vmax, aspect="auto")
            for r in range(3):
                for k in range(4):
                    v = M[r, k]; txt = fmt.format(v)
                    if i == 0 and g.loc[(Ps[r], Ws[k]), "no_plan"] > 0:
                        txt = f"{g.loc[(Ps[r], Ws[k]), 'infeasible']:.0f}+{g.loc[(Ps[r], Ws[k]), 'no_plan']:.0f}"
                    a.text(k, r, txt, ha="center", va="center", fontsize=11, color="white" if v > 0.55 * vmax else "black")
            a.set_xticks(range(4), Ws); a.set_yticks(range(3), Ps)
            if i == 0: a.set_title(c, fontsize=14)
    ax[0, 0].set_ylabel("Failed plans (of 75)\nviolations + no plan", fontsize=12)
    ax[1, 0].set_ylabel("Max regret (%)\nfeasible plans", fontsize=12)
    for a in ax.flat:
        for sp in a.spines.values(): sp.set_visible(False)
        a.tick_params(length=0)
    save(fig, "combos.png")


if __name__ == "__main__":
    p2_headroom(); response_curves(); water_margins(); weather(); combos()
