"""Figures for my_docs_md/Summary (2 pages).md. Run from the repo root:
    python Summary_figs/make_summary_figs.py
Crops reuse existing figures; new plots read the simulation CSVs (sources noted per function)."""
import pandas as pd, matplotlib.pyplot as plt
from PIL import Image

OUT = "Summary_figs/"
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
C = {"fixed": "#9aa5b1", "reopt": "#1f77b4", "on": "#2ca02c", "off1": "#ff7f0e", "off2": "#d62728"}

def save(fig, name):
    fig.tight_layout(); fig.savefig(OUT + name, dpi=200); plt.close(fig)

def regimes_top():
    """E1_regimes: top row (phi, compressor) + the bottom row's wet-bulb axis strip."""
    im = Image.open("Tower_Results_figs/E1_regimes.png")
    top, strip = im.crop((0, 0, im.width, 440)), im.crop((0, 872, im.width, im.height))
    out = Image.new("RGB", (im.width, top.height + strip.height), "white")
    out.paste(top, (0, 0)); out.paste(strip, (0, top.height)); out.save(OUT + "regimes_top.png")

def dryness_left():
    """E6_dryness: left panel only (water per kWh rejected vs dryness, three wet-bulbs)."""
    im = Image.open("Tower_Results_figs/E6_dryness.png"); im.crop((0, 0, 740, im.height)).save(OUT + "dryness.png")

def frontier():
    """Two-plant, reference P3-W0-C3, jobs fixed; scarcity value $0-50/m3 on top of tariffs (cooling_sim_frontier.csv)."""
    d = pd.read_csv("Sim_figs/cooling_sim_frontier.csv")
    d = d[(d.combo == "P3-W0-C3") & (d.scarcity <= 50)]
    fig, ax = plt.subplots(figsize=(4.6, 3.1))
    for x in (60, 85):                                          # kWh per m3 reference slopes
        ax.plot([0, 42], [0, 42 * x / 1e3], ls="--", lw=.8, color="0.6")
        ax.text(42, 42 * x / 1e3, f" {x} kWh/m³", va="center", fontsize=7, color="0.4")
    for day, g in d.groupby("day", sort=False):
        g = g.sort_values("scarcity"); b = g.iloc[0]
        dW, dE = b.V_cons - g.V_cons, g.E_fac - b.E_fac
        if dW.max() <= 0: continue                              # cold day: already at minimum tower water
        ax.plot(dW, dE, marker="o", ms=2.5, lw=1.2)
        ax.annotate(day, (dW.iloc[-1], dE.iloc[-1]), xytext=(4, -3), textcoords="offset points", ha="left", va="top", fontsize=8)
    ax.set(xlabel="Tower water saved (m³/day)", ylabel="Extra electricity (MWh/day)", xlim=(0, 50))
    ax.set_title("Water value \\$0 → \\$50/m³ (cold day: no change)", fontsize=9)
    ax.grid(alpha=.3); save(fig, "frontier.png")

def sensitivity():
    """Two-plant synthetic days, mean % change vs base (cooling_sim_scenarios.csv): largest unknowns only."""
    d = pd.read_csv("Sim_figs/cooling_sim_scenarios.csv")
    base = d[d.scenario == "base"].set_index("day")
    cases = {"GPU node 1.3× GPU": "GPU node / GPU 1.3", "GPU node 1.7× GPU": "GPU node / GPU 1.7", "Tower fan always 100%": "tower fan always 100%"}
    fig, axs = plt.subplots(1, 2, figsize=(4.6, 2.4), sharey=True)
    for ax, (var, fix, ttl) in zip(axs, [("E_fac", "E_fac_fixed", "Energy (%)"), ("V_cons", "V_cons_fixed", "Water consumed (%)")]):
        for i, (lab, sc) in enumerate(cases.items()):
            s = d[d.scenario == sc].set_index("day")
            f = (100 * (s[fix] / base[var] - 1)).mean(); r = (100 * (s[var] / base[var] - 1)).mean()
            ax.barh(i + .2, f, .38, color=C["fixed"], label="fixed schedule" if i == 0 else None)
            ax.barh(i - .2, r, .38, color=C["reopt"], label="re-optimized" if i == 0 else None)
            print(f"{lab:24s} {ttl:20s} fixed {f:+.1f}  reopt {r:+.1f}")
        ax.axvline(0, color="k", lw=.6); ax.set_title(ttl, fontsize=9); ax.grid(axis="x", alpha=.3)
    axs[0].set_yticks(range(3), list(cases)); axs[0].invert_yaxis()
    fig.legend(*axs[0].get_legend_handles_labels(), fontsize=7, frameon=False, ncol=2, loc="lower center")
    fig.tight_layout(rect=(0, .08, 1, 1)); fig.savefig(OUT + "sensitivity.png", dpi=200); plt.close(fig)

def offsite():
    """Tower-only NYC week, L/kWh IT: on-site vs off-site consumption (EIA-based, imports included, average attribution).
    Reads Offsite_figs/datacenter_days.csv (python offsite_accounting.py)."""
    d = pd.read_csv("Offsite_figs/datacenter_days.csv"); x = range(len(d)); w = .27
    fig, ax = plt.subplots(figsize=(4.6, 2.6))
    ax.bar([i - w for i in x], d.on_cons, w, color=C["on"], label="on-site (tower)")
    ax.bar(list(x), d.off_cons, w, color=C["off1"], label="off-site, as reported")
    ax.bar([i + w for i in x], d.off_cons_high, w, color=C["off2"], label="off-site, high (once-through nuclear 1.02 L/kWh)")
    ax.set_xticks(list(x), [s[5:].replace("-", "/") for s in d.day], fontsize=7)
    ax.set_ylabel("Water consumed (L/kWh IT)"); ax.grid(axis="y", alpha=.3); ax.set_ylim(0, 1.6)
    ax.legend(fontsize=7, frameon=False, ncol=1, loc="upper left")
    ax.set_title(f"NYC week, NY grid incl. imports (hydro evaporation charged: {d.off_cons_hydro.min():.1f}–{d.off_cons_hydro.max():.1f})", fontsize=8)
    save(fig, "offsite.png")

def combos_matrix():
    """All 36 combinations, two-plant NYC sweep (Sim_figs/test/sweep_by_combo.csv): failed plans and max regret (kept)."""
    import numpy as np
    d = pd.read_csv("Sim_figs/test/sweep_by_combo.csv").set_index("combo")
    P, W, Cs = ["P1", "P2", "P3"], ["W0", "W1", "W2", "W3"], ["C1", "C2", "C3"]
    fig, axs = plt.subplots(2, 3, figsize=(9.6, 4.6), sharey=True)
    for j, c in enumerate(Cs):
        fail = np.array([[d.loc[f"{p}-{w}-{c}", "infeasible"] + d.loc[f"{p}-{w}-{c}", "no_plan"] for w in W] for p in P])
        reg = np.array([[d.loc[f"{p}-{w}-{c}", "regret_fixed_max"] for w in W] for p in P])
        for i, (M, cmap, vmax, fmt) in enumerate([(fail, "Reds", 75, "{:.0f}"), (reg, "Blues", 14, "{:.2f}")]):
            ax = axs[i, j]; ax.imshow(M, cmap=cmap, vmin=0, vmax=vmax, aspect="auto")
            for a in range(3):
                for b in range(4):
                    if i == 0:
                        ni, nn = d.loc[f"{P[a]}-{W[b]}-{c}", "infeasible"], d.loc[f"{P[a]}-{W[b]}-{c}", "no_plan"]
                        txt = f"{ni}+{nn}" if nn else f"{ni}"
                    else: txt = fmt.format(M[a, b])
                    ax.text(b, a, txt, ha="center", va="center", fontsize=8, color="white" if M[a, b] > .6 * vmax else "black")
            ax.set_xticks(range(4), W); ax.set_yticks(range(3), P); ax.grid(False)
            for sp in ax.spines.values(): sp.set_visible(False)
            if i == 0: ax.set_title(c, fontsize=10)
    axs[0, 0].set_ylabel("failed plans of 75\n(infeasible + no plan)", fontsize=8); axs[1, 0].set_ylabel("max regret (%),\ncontrols kept", fontsize=8)
    save(fig, "combos_matrix.png")

def cooling_intensity():
    """Tower-only, T_db = T_wb + 5, cheaper-electricity mode: compressor and total cooling electricity per kW of load.
    C1 and C2 per-kW values don't depend on load (above min flow); C3 shown at 30, 60, 90% of capacity."""
    import sys, numpy as np
    src = open("cooling_sim.py").read().split('if "--sweep" in sys.argv:')[0]
    argv = sys.argv; sys.argv = ["x", "--tower-only"]; env = {"__name__": "x"}; exec(compile(src, "cooling_sim.py", "exec"), env); sys.argv = argv
    T = np.arange(-2, 28.01, .25)
    fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.0), sharex=True)
    cases = [(1, .6, "#9aa5b1", "C1"), (2, .6, "#1f77b4", "C2"), (3, .3, "#fdae6b", "C3, 30% load"),
             (3, .6, "#ff7f0e", "C3, 60% load"), (3, .9, "#a63603", "C3, 90% load")]
    for mc, lf, col, lab in cases:
        Q = lf * env["CAPS"]["tower"] + 0 * T
        off = env["chain"](Q, 1., mc, T + 5, T, hx_on=False); on = env["chain"](Q, 1., mc, T + 5, T, hx_on=True)
        pick = (on[0] < off[0]) & (mc >= 2)
        pc = np.where(pick, on[4]["P_ch_wet"], off[4]["P_ch_wet"]); tot = np.where(pick, on[0], off[0])
        axs[0].plot(T, 1e3 * pc / Q, color=col, label=lab); axs[1].plot(T, 1e3 * tot / Q, color=col, label=lab)
    axs[0].set(title="Compressor electricity (W per kW of load)", xlabel="Outdoor wet-bulb (°C)")
    axs[1].set(title="All cooling electricity (W per kW of load)", xlabel="Outdoor wet-bulb (°C)")
    for a in axs: a.grid(alpha=.3)
    axs[0].legend(fontsize=7, frameon=False); save(fig, "cooling_intensity.png")

def water_marginal():
    """dW/dQ vs wet-bulb panel from Water_Models_figs/water_bias_dWdQ.png (unseen-plants test, top right)."""
    im = Image.open("Water_Models_figs/water_bias_dWdQ.png"); w, h = im.size
    im.crop((w // 2, 0, w, h // 2)).save(OUT + "water_marginal.png")

def power_models():
    """Left: GPU power vs load (panel A of Power_Models_figs/gpu_benchmark.png). Right: held-out WAPE by model,
    values from my_docs_md/Power & Water Models (merged).md (section 1.3) and the GPU benchmark figure."""
    import numpy as np
    im = Image.open("Power_Models_figs/gpu_benchmark.png"); w, h = im.size
    a = im.crop((0, int(h * .08), int(w * .238), h)); a.save(OUT + "_tmp_a.png")
    fig, ax = plt.subplots(figsize=(4.4, 3.4))
    tests = ["CPU, unseen\nload levels", "GPU, unseen\nbatch size", "GPU, unseen\njob"]
    vals = {"P1": [4.2, 2.7, 13.6], "P2": [3.0, 1.6, 12.0], "P3": [1.6, 1.5, 11.5], "P4": [np.nan, np.nan, 6.2]}
    cols = {"P1": "#2a78d6", "P2": "#eb6834", "P3": "#1aae76", "P4": "#e879a0"}
    x = np.arange(3); wd = .2
    for k, (m, v) in enumerate(vals.items()):
        b = ax.bar(x + (k - 1.5) * wd, v, wd, color=cols[m], label=m)
        for xi, vi in zip(x + (k - 1.5) * wd, v):
            if not np.isnan(vi): ax.text(xi, vi + .2, f"{vi:g}", ha="center", fontsize=6.5)
    ax.set_xticks(x, tests, fontsize=8); ax.set_ylabel("held-out WAPE (%)"); ax.grid(axis="y", alpha=.3)
    ax.legend(fontsize=7, frameon=False); ax.set_title("Prediction error (P4: memory + FP32 + utilization)", fontsize=8)
    fig.tight_layout(); fig.savefig(OUT + "_tmp_c.png", dpi=200); plt.close(fig)
    b = Image.open(OUT + "_tmp_c.png"); b = b.resize((int(b.width * a.height / b.height), a.height))
    out = Image.new("RGB", (a.width + b.width, a.height), "white"); out.paste(a, (0, 0)); out.paste(b, (a.width, 0))
    out.save(OUT + "power_models.png")
    import os; os.remove(OUT + "_tmp_a.png"); os.remove(OUT + "_tmp_c.png")

if __name__ == "__main__":
    regimes_top(); dryness_left(); frontier(); sensitivity(); offsite(); combos_matrix(); cooling_intensity(); water_marginal(); power_models()
