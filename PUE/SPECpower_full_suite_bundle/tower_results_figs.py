"""Figures and summary tables for 'my_docs_md/Tower-Only Cooling - Results.md'.
Needs the tower-only runs first:  python cooling_sim.py --tower-only  and  python cooling_sim.py --real --tower-only
Run: python tower_results_figs.py  ->  Tower_Results_figs/*.png, my_docs_md/Results/tower_only_experiments_E1-E8.md"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

OUT = Path("Tower_Results_figs"); OUT.mkdir(exist_ok=True)
SYN, NYC = Path("Sim_figs/tower_only"), Path("Sim_figs/test/tower_only")
REF = "P3-W0-C3"
# plain matplotlib style: default colors, no chrome; the document explains the figures
C = plt.rcParams["axes.prop_cycle"].by_key()["color"]
INK = AXIS = MUTED = "0.4"; GRID = "0.9"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False, "font.size": 9})
save = lambda fig, n: (fig.savefig(OUT / n, dpi=150, bbox_inches="tight"), plt.close(fig))
md = []                                                      # summary tables, pasted into the results document

# ---------- load the model (functions only) in tower-only mode ----------
sys.argv = ["cooling_sim.py", "--tower-only"]
src = open("cooling_sim.py").read(); M = {"__name__": "cooling_sim"}
exec(src[:src.index("# Simulate and store results")], M)
chain, evap, CAPS, CAP_REJ = M["chain"], M["evap"], M["CAPS"], M["CAP_REJ"]
CHWS, DT, APP, HX, TW_MIN, FAN = (M[k] for k in ("CHWS", "DT", "APP", "HX", "TW_MIN", "FAN"))

def regimes(*a, **k): pass                                   # no regime bands (explained in the text)
TP = 6

# ---------- E1: wet-bulb sweep at fixed load ----------
Q = .6 * CAPS["tower"]; T = np.arange(-2, 28.01, .02); TDB = T + 5
r2 = chain(Q + 0 * T, 1., 2, TDB, T)[4]; o3 = chain(Q + 0 * T, 1., 3, TDB, T); r3 = o3[4]; Qr3 = o3[1]
Qr2 = chain(Q + 0 * T, 1., 2, TDB, T)[1]
w_ctl = evap(Qr3, CAP_REJ, 0, TDB, T, r3["econ"] > 0); w_fl = evap(Qr3, CAP_REJ, 0, TDB, T)
fig, ax = plt.subplots(2, 2, figsize=(10, 6.4), sharex=True)
a = ax[0, 0]; regimes(a)
a.plot(T, r2["f_hx"], color=C[0], label="C2")
a.plot(T, r3["f_hx"], color=C[1], label="C3")
a.set_title("Economizer share φ", pad=TP); a.set(ylabel="φ (–)", ylim=(-.03, 1.08)); a.legend(loc="center right")
a = ax[0, 1]; regimes(a)
a.plot(T, 1e3 * r2["P_ch_wet"] / Q, color=C[0], label="C2"); a.plot(T, 1e3 * r3["P_ch_wet"] / Q, color=C[1], label="C3")
a.set_title("Compressor power per kW of cooling load", pad=TP); a.set(ylabel="W per kW"); a.legend(loc="upper left")
a = ax[1, 0]; regimes(a, False)
a.plot(T, T + APP, color=C[0], label="C2"); a.plot(T, r3["T_cw"], color=C[1], label="C3")
a.axhline(TW_MIN, color=MUTED, lw=1, ls="--", label="18 °C condenser minimum")
a.set(title="Tower leaving-water temperature", ylabel="°C", xlabel="Outdoor wet-bulb (°C)"); a.legend(loc="upper left")
a = ax[1, 1]; regimes(a, False)
a.plot(T, 1e3 * r2["P_tower_fan"] / Q, color=C[0], label="C2")
a.plot(T, 1e3 * r3["P_tower_fan"] / Q, color=C[1], label="C3")
a.set(title="Tower-fan power per kW of cooling load", ylabel="W per kW", xlabel="Outdoor wet-bulb (°C)"); a.legend(loc="upper right")
fig.tight_layout(); save(fig, "E1_regimes.png")

fig, ax = plt.subplots(1, 2, figsize=(10, 3.4))
a = ax[0]; regimes(a)
a.plot(T, Qr2 / Q, color=C[0], label="C2"); a.plot(T, Qr3 / Q, color=C[1], label="C3")
a.set_title("Tower heat per kW of cooling load", pad=TP); a.set(ylabel="$Q_{rej}/Q_{load}$ (–)", xlabel="Outdoor wet-bulb (°C)"); a.legend()
a = ax[1]; regimes(a)
a.plot(T, w_ctl / Qr3, color=C[1], label="W0, economizer control (tower at $T_{wb}$+4)")
a.plot(T, w_fl / Qr3, color=C[2], label="W0, tower held at ≥ 18 °C (old control)")
a.axhline(3600 / 2430, color=MUTED, lw=1, ls="--", label="latent only (1.48 L/kWh)")
a.set_title("Tower evaporation per kWh rejected (C3)", pad=TP); a.set(ylabel="L per kWh", xlabel="Outdoor wet-bulb (°C)")
a.legend(loc="lower right"); fig.tight_layout(); save(fig, "E1_heat_water.png")
# economizer on vs off (C3): compressor saving vs extra tower-fan power, and water
off = chain(Q + 0 * T, 1., 3, TDB, T, hx_on=False); ro = off[4]
w_off = evap(off[1], CAP_REJ, 0, TDB, T)
sav, pen = 1e3 * (ro["P_ch_wet"] - r3["P_ch_wet"]) / Q, 1e3 * (r3["P_tower_fan"] - ro["P_tower_fan"]) / Q
net = 1e3 * (off[0] - o3[0]) / Q                              # all plant electricity in chain(): comp + CW pump + fan
on = r3["f_hx"] > 0; xo = T[on & (net < 0)].min() if np.any(on & (net < 0)) else np.nan
fig, ax = plt.subplots(1, 2, figsize=(10, 3.4))
a = ax[0]; regimes(a, xc=14.8)
a.plot(T, sav, color=C[0], label="Compressor power saved"); a.plot(T, pen, color=C[1], label="Extra tower-fan power")
a.plot(T, net, color=INK, lw=1.4, label="Net saving (incl. pump)"); a.axhline(0, color=AXIS, lw=1)
a.set_title("Economizer on vs off: electricity (C3)", pad=TP); a.set(ylabel="W per kW of load", xlabel="Outdoor wet-bulb (°C)", xlim=(-2, 16))
a.legend(loc="lower left")
a = ax[1]; regimes(a, xc=14.8)
a.plot(T, 100 * (w_ctl / w_off - 1), color=C[1], label="Water consumed, economizer vs off")
a.axhline(0, color=AXIS, lw=1); a.set_title("Economizer on vs off: tower water (C3, W0)", pad=TP)
a.set(ylabel="% change", xlabel="Outdoor wet-bulb (°C)", xlim=(-2, 16)); a.legend(loc="lower right")
fig.tight_layout(); save(fig, "E1_economizer_net.png")
md += [f"### E1b · economizer on vs off (C3, Q_load = {Q:.0f} kW): net electricity saving turns negative from T_wb = {xo:.1f} °C\n",
       "| T_wb (°C) | φ | compressor saved (W/kW) | extra fan (W/kW) | net saved (W/kW) | water change (%) |", "|---:|---:|---:|---:|---:|---:|"]
for p in [-2, 2, 5, 6.5, 8, 10, 11, 11.5, 12, 12.4]:
    i = int(np.argmin(abs(T - p))); md.append(f"| {p} | {r3['f_hx'][i]:.3f} | {sav[i]:.1f} | {pen[i]:.1f} | {net[i]:.1f} | {100*(w_ctl[i]/w_off[i]-1):+.1f} |")
md.append("")
# E1c: economizer break-even vs load (electricity only, and with water priced at the code's effective $/m3 consumed)
PW = (M["C_WD"] * M["COC"] / (M["COC"] - 1) + M["C_DIS"] / (M["COC"] - 1) + M["C_SCARCE"]) / 1e3   # $/L consumed
md += ["### E1c · economizer break-even vs load (C3; T_db = T_wb + 5)\n",
       f"| load (% of capacity) | full free cooling up to (°C) | net electricity < 0 from (°C) | cost-optimal up to, $0.10/kWh & ${1e3*PW:.1f}/m³ (°C) |",
       "|---:|---:|---:|---:|"]
for lf in (.3, .6, .9):
    q = lf * CAPS["tower"]; a_ = chain(q + 0 * T, 1., 3, TDB, T); b_ = chain(q + 0 * T, 1., 3, TDB, T, hx_on=False)
    fa = a_[4]["f_hx"]; dP = b_[0] - a_[0]
    dW = evap(a_[1], CAP_REJ, 0, TDB, T, a_[4]["econ"] > 0) - evap(b_[1], CAP_REJ, 0, TDB, T)
    full = T[fa >= .99].max() if np.any(fa >= .99) else np.nan
    neg = T[(fa > 0) & (dP < 0)].min() if np.any((fa > 0) & (dP < 0)) else np.nan
    opt = T[(fa > 0) & (.10 * dP > PW * dW)].max()
    md.append(f"| {100*lf:.0f} | {full:.1f} | {neg:.1f} | {opt:.1f} |")
md.append("")
# E1d: hourly HX rule decision map (load x wet-bulb), C3 + W0, $0.10/kWh and the code's water price; P_IT = Q_load
LF, TW = np.arange(.3, 1.001, .05), np.arange(-2, 16.01, .1)
lf, tw = np.meshgrid(LF, TW, indexing="ij"); q, tdb = lf * CAPS["tower"], tw + 5
a_, b_ = chain(q, 1., 3, tdb, tw), chain(q, 1., 3, tdb, tw, hx_on=False)
wa = evap(a_[1], CAP_REJ, 0, tdb, tw, a_[4]["econ"] > 0) / 1e3; wb_ = evap(b_[1], CAP_REJ, 0, tdb, tw) / 1e3   # m3/h
dP, dW = a_[0] - b_[0], wa - wb_                       # on - off: kW, m3/h
cost = lambda P, W: .10 * (q + P) + PW * 1e3 * W
hx = a_[4]["f_hx"] > 0; use = hx & (cost(a_[0], wa) <= cost(b_[0], wb_))
cat = np.select([~hx, (dP < 0) & (dW < 0), use, (dP < 0) & ~use], [0, 1, 2, 3], 4)   # 4: dominated (dP>=0, dW>=0)
names = ["HX gives no free cooling", "HX on: saves electricity and water", "HX on: saves electricity, costs water (worth it)",
         "HX off: saves electricity, but water costs more", "HX off: costs electricity and water"]
cols = [GRID, C[2], C[0], C[3], C[7]]
from matplotlib.colors import ListedColormap
fig, ax = plt.subplots(figsize=(9, 3.8))
ax.pcolormesh(TW, 100 * LF, cat, cmap=ListedColormap(cols), vmin=-.5, vmax=4.5, shading="nearest")
for k in range(5): ax.bar(0, 0, color=cols[k], label=names[k])
ax.set(xlabel="Outdoor wet-bulb (°C)",
       ylabel="Cooling load (% of capacity)", xlim=(-2, 16), ylim=(27.5, 102.5)); ax.grid(False)
ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=8); fig.tight_layout(); save(fig, "E1d_hx_decision.png")
ok_all = bool(np.all(a_[3]) and np.all(b_[3])); conv = float(max(a_[4]["conv_T"].max(), b_[4]["conv_T"].max()))
md += [f"### E1d · hourly HX decision map: both modes feasible everywhere: {ok_all}; max fixed-point change {conv:.3f} K\n",
       "| load (%) | HX saves both up to (°C) | HX on (worth it) up to (°C) | HX off from (°C) |", "|---:|---:|---:|---:|"]
for i, l in enumerate(LF):
    if round(100 * l) % 10: continue
    up = lambda m: f"{TW[m[i]].max():.1f}" if m[i].any() else "–"
    md.append(f"| {100*l:.0f} | {up(cat == 1)} | {up(use)} | {TW[hx[i] & ~use[i]].min():.1f} |" if (hx[i] & ~use[i]).any() else f"| {100*l:.0f} | {up(cat == 1)} | {up(use)} | – |")
md.append("")
pts = [-2, 5, 6.5, 7.5, 10, 12.5, 14, 20, 26]; ix = [int(np.argmin(abs(T - p))) for p in pts]
md += ["### E1 · fixed-load sweep (Q_load = %.0f kW)\n" % Q,
       "| T_wb (°C) | φ C2 | φ C3 | P_comp C2 (W/kW) | P_comp C3 (W/kW) | T_cw C3 (°C) | fan C3 (W/kW) | Q_rej/Q C3 | W0 L/kWh_rej (econ / floor) |",
       "|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
for p, i in zip(pts, ix):
    md.append(f"| {p} | {r2['f_hx'][i]:.3f} | {r3['f_hx'][i]:.3f} | {1e3*r2['P_ch_wet'][i]/Q:.1f} | {1e3*r3['P_ch_wet'][i]/Q:.1f} | "
              f"{r3['T_cw'][i]:.1f} | {1e3*r3['P_tower_fan'][i]/Q:.1f} | {Qr3[i]/Q:.4f} | {w_ctl[i]/Qr3[i]:.3f} / {w_fl[i]/Qr3[i]:.3f} |")

# ---------- E2/E3: daily results, reference chain ----------
def load(path, real):
    h = pd.read_csv(path / "cooling_sim_hourly.csv"); h = h[h.combo == REF].copy()
    if real:
        R = pd.read_csv("Real Traces for Simulation/historical_inputs_2024.csv")
        h["T_db"], h["T_wb"] = R.T_db_C.values, R.T_wb_C.values
    else:
        w = M["DAYS"]                                     # synthetic weather from cooling_sim (tower-only, not --real)
        h["T_db"] = np.select([h.day == d for d in w], [w[d][0][h.hour.values] for d in w])
        h["T_wb"] = np.select([h.day == d for d in w], [w[d][1][h.hour.values] for d in w])
    return h
H = pd.concat([load(SYN, False), load(NYC, True)], ignore_index=True)
H["P_pump_cw"], H["P_pump_chw"] = H.P_cw_pump, H.W_chw_pump / M["ETA_M"]
g = H.groupby("day", sort=False)
D = pd.DataFrame({"T_wb mean": g.T_wb.mean(), "T_wb min–max": g.T_wb.agg(lambda s: f"{s.min():.1f}–{s.max():.1f}"),
    "E_IT (MWh)": g.P_IT.sum() / 1e3, "E_fac (MWh)": g.P_fac.sum() / 1e3, "PUE": g.P_fac.sum() / g.P_IT.sum(),
    "WUE wd (L/kWh)": 1e3 * g.V_wd.sum() / g.P_IT.sum(), "cons (L/kWh)": 1e3 * g.V_cons.sum() / g.P_IT.sum(),
    "L/kWh_rej": 1e3 * g.V_cons.sum() / g.Q_rej.sum(), "Q_rej/Q_load": g.Q_rej.sum() / g.Q_plant.sum(),
    "h full": g.f_hx.apply(lambda s: int((s >= .99).sum())), "h partial": g.f_hx.apply(lambda s: int(((s > 0) & (s < .99)).sum())),
    "h chiller": g.f_hx.apply(lambda s: int((s == 0).sum())), "φ mean": g.f_hx.mean(),
    "chiller (MWh)": g.P_ch_wet.sum() / 1e3, "CW pump": g.P_pump_cw.sum() / 1e3, "tower fan": g.P_tower_fan.sum() / 1e3})
assert H.P_hall_fan.abs().max() == 0 and H.P_pump_chw.abs().max() == 0   # simplified boundary (cooling_sim TOWER_ONLY)
def to_md(df):                                               # markdown table without the tabulate dependency
    fmt = lambda v: f"{v:.3f}" if isinstance(v, float) else str(v)
    return "\n".join(["| day | " + " | ".join(df.columns) + " |", "|---" * (len(df.columns) + 1) + "|"]
                     + [f"| {i} | " + " | ".join(fmt(v) for v in r) + " |" for i, r in zip(df.index, df.values.tolist())])
md += ["\n### E2/E3 · daily totals, reference chain P3-W0-C3\n", to_md(D)]

NS = int((~D.index.str.startswith("2024")).sum())             # synthetic days, before the NYC days
lab = [d.replace("2024-", "NYC ").replace("-", "/", 1) if d.startswith("2024") else d for d in D.index]
comp = [("chiller (MWh)", "Chiller compressor"), ("tower fan", "Tower fan"), ("CW pump", "Tower-water pump")]
fig, ax = plt.subplots(1, 3, figsize=(12, 3.6), gridspec_kw={"width_ratios": [1.6, 1, 1]})
a = ax[0]; x = np.arange(len(D)); bot = np.zeros(len(D))
for (k, n), c in zip(comp, C):
    a.bar(x, D[k], bottom=bot, color=c, width=.62, label=n, edgecolor="white", linewidth=1.2); bot += D[k].values
a.set_xticks(x, lab, rotation=30, ha="right"); a.set(title="Cooling electricity by component", ylabel="MWh per day")
a.legend(ncol=2, loc="upper center", bbox_to_anchor=(.5, -.32)); a.grid(axis="x", visible=False)
a = ax[1]; a.bar(x, D["PUE"] - 1, bottom=1, color=C[0], width=.62); a.set_ylim(1, D.PUE.max() + .04)
a.set_xticks(x, lab, rotation=30, ha="right"); a.set(title="PUE", ylabel="facility / IT energy"); a.grid(axis="x", visible=False)
a = ax[2]; w = .36
a.bar(x - w / 2, D["WUE wd (L/kWh)"], w, color=C[0], label="Withdrawal (WUE)", edgecolor="white", linewidth=1)
a.bar(x + w / 2, D["cons (L/kWh)"], w, color=C[1], label="Consumption", edgecolor="white", linewidth=1)
a.set_xticks(x, lab, rotation=30, ha="right"); a.set(title="Site water per kWh of IT", ylabel="L per kWh"); a.legend(loc="upper right")
a.grid(axis="x", visible=False); fig.tight_layout(); save(fig, "E2E3_daily.png")

# NYC week, hourly
N = H[H.day.str.startswith("2024")].reset_index(drop=True); t = np.arange(len(N))
fig, ax = plt.subplots(4, 1, figsize=(11, 8.6), sharex=True, gridspec_kw={"height_ratios": [1, .8, 1.3, 1]})
a = ax[0]; a.plot(t, N.T_db, color=C[1], label="Dry-bulb"); a.plot(t, N.T_wb, color=C[0], label="Wet-bulb")
a.set(title="Outdoor air, NYC May 13–17 2024", ylabel="°C"); a.legend(loc="upper left", ncol=2)
a = ax[1]; a.fill_between(t, 0, N.f_hx, step="mid", color=C[0], alpha=.85, lw=0); a.set(title="Economizer share φ (C3)", ylabel="φ (–)", ylim=(0, 1))
a = ax[2]; ys = [N.P_ch_wet, N.P_tower_fan, N.P_pump_cw]
a.stackplot(t, *ys, colors=C[:3], labels=[n for _, n in comp], step="mid", edgecolor="white", linewidth=.4)
a.set(title="Cooling electricity", ylabel="kW"); a.legend(loc="upper left", ncol=3)
a = ax[3]; a.plot(t, 1e3 * N.V_cons, color=C[1], label="Consumption"); a.plot(t, 1e3 * N.V_wd, color=C[0], label="Withdrawal")
a.set(title="Tower water", ylabel="L per h", xlabel="Hour of week (Mon 00:00 → Fri 23:00)"); a.legend(loc="upper left", ncol=2)
for a in ax:
    for d in range(1, 5): a.axvline(24 * d, color=AXIS, lw=.8)
a.set_xticks(np.arange(0, 121, 12)); fig.tight_layout(); save(fig, "E3_nyc_week.png")

# ---------- E4: model fidelity (cooling and water layers), predicted vs reference ----------
TT = pd.concat([pd.read_csv(SYN / "cooling_sim_totals.csv"), pd.read_csv(NYC / "cooling_sim_totals.csv")], ignore_index=True)
ref = TT[TT.combo == REF].set_index("day")
def err(combos):
    s = TT[TT.combo.isin(combos)].copy()
    s["dE"] = 100 * (s.E_fac / ref.loc[s.day, "E_fac"].values - 1); s["dW"] = 100 * (s.V_cons / ref.loc[s.day, "V_cons"].values - 1)
    return s
cl, wl = err([f"P3-W0-C{c}" for c in (1, 2, 3)]), err([f"P3-W{w}-C3" for w in (0, 1, 2, 3)])
days = list(D.index); y = np.arange(len(days))
fig, ax = plt.subplots(1, 3, figsize=(12, 3.6), sharey=True)
for a, s, key, lv, ttl in ((ax[0], cl, "dE", ("C1", "C2"), "Facility energy: cooling model"),
                           (ax[1], cl, "dW", ("C1", "C2"), "Water consumed: cooling model"),
                           (ax[2], wl, "dW", ("W1", "W2", "W3"), "Water consumed: water model")):
    for k, (m, c) in enumerate(zip(lv, C)):
        v = s[s.combo.str.contains(m)].set_index("day").reindex(days)[key]
        a.scatter(v, y + (k - (len(lv) - 1) / 2) * .17, s=26, color=c, label=m, edgecolor="white", linewidth=.8, zorder=3)
    a.axvline(0, color=AXIS, lw=1); a.set_title(ttl, pad=20); a.set(xlabel="% vs reference P3-W0-C3 (= 0)")
    a.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=len(lv), borderaxespad=.2, handletextpad=.2)
ax[0].set_yticks(y, [l for l in lab]); ax[0].invert_yaxis(); fig.tight_layout(); save(fig, "E4_model_fidelity.png")
md += ["\n### E4 · prediction error vs reference (%), and decision regret (%)\n",
       "| day | E_fac C1 | E_fac C2 | V_cons C1 | V_cons C2 | V_cons W1 | V_cons W2 | V_cons W3 | max regret, all 36 combos |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
for d in days:
    q = lambda s, m, k: s[(s.day == d) & s.combo.str.contains(m)][k].iloc[0]
    md.append(f"| {d} | {q(cl,'C1','dE'):+.1f} | {q(cl,'C2','dE'):+.1f} | {q(cl,'C1','dW'):+.1f} | {q(cl,'C2','dW'):+.1f} | "
              f"{q(wl,'W1','dW'):+.1f} | {q(wl,'W2','dW'):+.1f} | {q(wl,'W3','dW'):+.1f} | {TT[TT.day == d].regret_pct.max():.2f} |")

# ---------- E5: sensitivity (reference chain re-optimized), NYC week + synthetic ----------
S = pd.concat([pd.read_csv(SYN / "cooling_sim_scenarios.csv"), pd.read_csv(NYC / "cooling_sim_scenarios.csv")], ignore_index=True)
b = S[S.scenario == "base"].set_index("day")
S["dE"] = 100 * (S.E_fac / b.loc[S.day, "E_fac"].values - 1); S["dW"] = 100 * (S.V_wd / b.loc[S.day, "V_wd"].values - 1)
S["dC"] = 100 * (S.V_cons / b.loc[S.day, "V_cons"].values - 1)
Sm = S[S.scenario != "base"].groupby("scenario")[["dE", "dC", "dW"]].agg(["min", "max", "mean"])
order = ["min flow 40%", "COP +10%", "COP -10%", "pump dp ~ flow^2", "tower fan always 100%",
         "network+storage 5%", "network+storage 10%", "cycles C = 6", "cycles C = 3", "GPU node / GPU 1.3", "GPU node / GPU 1.7",
         "GPU node 1.3, plant fixed", "GPU node 1.7, plant fixed"][::-1]
fig, ax = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
for a, k, ttl in ((ax[0], "dE", "Facility energy"), (ax[1], "dW", "Water withdrawn")):
    lo, hi, mu = Sm.loc[order, (k, "min")], Sm.loc[order, (k, "max")], Sm.loc[order, (k, "mean")]
    yy = np.arange(len(order)); a.hlines(yy, lo, hi, color=C[0], lw=2.2, alpha=.45)
    a.scatter(mu, yy, color=C[0], s=22, zorder=3, label=f"mean over {S.day.nunique()} days (bar: min–max)")
    a.axvline(0, color=AXIS, lw=1); a.set(title=ttl + ": change vs base", xlabel="%")
ax[0].set_yticks(np.arange(len(order)), order); ax[0].invert_yaxis()
ax[0].legend(loc="lower left", bbox_to_anchor=(0, 1.06)); fig.tight_layout(); save(fig, "E5_sensitivity.png")
md += ["\n### E5 · sensitivity, % change vs base (mean [min, max] over all days)\n", "| scenario | facility energy | water consumed | water withdrawn |", "|---|---|---|---|"]
for sc in order[::-1]:
    f = lambda k: f"{Sm.loc[sc, (k, 'mean')]:+.1f} [{Sm.loc[sc, (k, 'min')]:+.1f}, {Sm.loc[sc, (k, 'max')]:+.1f}]"
    md.append(f"| {sc} | {f('dE')} | {f('dC')} | {f('dW')} |")

# ---------- E6: dryness vs heat (C3 + W0, 60% load): wet-bulb fixed, dry-bulb varied; HX rule, forced on, forced off ----------
q6 = .6 * CAPS["tower"]; dd = np.arange(1, 20.01, .5); PWm3 = 1e3 * PW
def modes(q, tdb, twb, app=4.):                       # (P_cool kW, Q_rej kW, W m3/h, phi) for HX off and HX on
    on_, off_ = chain(q, 1., 3, tdb, twb, app=app), chain(q, 1., 3, tdb, twb, hx_on=False)
    w_on = evap(on_[1], CAP_REJ, 0, tdb, twb, on_[4]["econ"] > 0, app) / 1e3; w_off = evap(off_[1], CAP_REJ, 0, tdb, twb) / 1e3
    return (off_[0], off_[1], w_off, 0 * q), (on_[0], on_[1], w_on, on_[4]["f_hx"])
fig, ax = plt.subplots(1, 2, figsize=(10, 3.4)); md += ["\n### E6 · dryness vs heat (C3, W0, 60% load)\n",
    "| wet-bulb (°C) | dry − wet (K) | L/kWh rejected (rule) | forced off | forced on | PUE (rule) |", "|---:|---:|---:|---:|---:|---:|"]
for k, wbv in enumerate((8., 15., 22.)):
    tw6, tdb6 = wbv + 0 * dd, wbv + dd
    off6, on6 = modes(q6 + 0 * dd, tdb6, tw6)
    use = (on6[3] > 0) & (.10 * on6[0] + PWm3 * on6[2] <= .10 * off6[0] + PWm3 * off6[2])
    sel = [np.where(use, a_, b_) for a_, b_ in zip(on6, off6)]
    L = lambda m: 1e3 * m[2] / m[1]
    ax[0].plot(dd, L(sel), color=C[k], label=f"wet-bulb {wbv:.0f} °C")
    for dv in (2, 10, 20):
        i = int(np.argmin(abs(dd - dv)))
        md.append(f"| {wbv:.0f} | {dv} | {L(sel)[i]:.3f} | {L(off6)[i]:.3f} | {L(on6)[i]:.3f} | {1 + sel[0][i] / q6:.4f} |")
ax[0].set(xlabel="Dry-bulb − wet-bulb (K)", ylabel="L per kWh rejected"); ax[0].legend()
lf6 = np.arange(.3, 1.001, .05); q6s = lf6 * CAPS["tower"]; off6, on6 = modes(q6s, 20. + 0 * lf6, 15. + 0 * lf6)
ax[1].plot(100 * lf6, 1e3 * off6[2] / off6[1], color=C[0]); ax[1].set(xlabel="Cooling load (% of capacity)", ylabel="L per kWh rejected")
fig.tight_layout(); save(fig, "E6_dryness.png")
md += ["", f"Load 30→100% at wet-bulb 15 °C, dry-bulb 20 °C (HX off): {1e3*off6[2][0]/off6[1][0]:.3f} → {1e3*off6[2][-1]/off6[1][-1]:.3f} L/kWh rejected"]
# direct Braun check of the interpolated table (setpoint control, chiller-only target max(wb+4, 18))
import refine_water_validation as rw
cal = rw.calibrate(1.25); md += ["\n**Braun table vs direct calculation** (L/kWh rejected)\n", "| load | dry-bulb | wet-bulb | table | direct | error |", "|---:|---:|---:|---:|---:|---:|"]
for l, db, wbv in ((.6, 20.5, 15.5), (.6, 35.3, 15.2), (.45, 12.7, 8.6), (.75, 30.1, 22.3), (.9, 41.0, 17.4)):
    tb = float(M["braun_op"](np.array(l * CAP_REJ), CAP_REJ, np.array(db), np.array(wbv))[0]) / (l * CAP_REJ)
    e, _, _ = rw.braun_hour(l * rw.CAP, db, wbv, 1.25, "setpoint", cal, setpoint=max(wbv + 4., TW_MIN), flow_frac=max(M["F_MIN"], l), full=True)
    dr = e / (l * rw.CAP); md.append(f"| {l:.2f} | {db} | {wbv} | {tb:.3f} | {dr:.3f} | {100*(tb/dr-1):+.1f}% |")

# ---------- E7: joint control, HX off or on with tower approach a (C3 + W0), vs the current rule (a = 4 K) ----------
APPS = (4., 5., 6., 7., 8., 10.); T7 = np.arange(-2, 16.01, .05)
def best(q, T_, pw, apps):                             # per point: cheapest of HX off / on at each a; returns dict
    tdb_ = T_ + 5; off_, _ = modes(q + 0 * T_, tdb_, T_)
    b = dict(P=off_[0], W=off_[2], phi=0 * T_, a=0 * T_, c=.10 * off_[0] + pw * off_[2])
    for a_ in apps:
        _, on_ = modes(q + 0 * T_, tdb_, T_, a_); c = .10 * on_[0] + pw * on_[2]; u = (on_[3] > 0) & (c < b["c"])
        b = {k: np.where(u, v, b[k]) for k, v in dict(P=on_[0], W=on_[2], phi=on_[3], a=a_ + 0 * T_, c=c).items()}
    return b, off_
q7 = .6 * CAPS["tower"]; R7, off7 = best(q7, T7, PWm3, (4.,)); J7, _ = best(q7, T7, PWm3, APPS)
fig, ax = plt.subplots(1, 3, figsize=(12, 3.3))
for b_, lab, c in ((R7, "rule (4 K)", C[0]), (J7, "joint", C[1])):
    ax[0].plot(T7, 1e3 * (off7[0] - b_["P"]) / q7, color=c, label=lab); ax[1].plot(T7, 100 * (b_["W"] / off7[2] - 1), color=c, label=lab)
ax[2].plot(T7, np.where(J7["a"] > 0, J7["a"], np.nan), color=C[1])
for a_, t in zip(ax, ("Electricity saved vs HX off (W/kW)", "Water vs HX off (%)", "Chosen tower approach (K)")): a_.set(title=t, xlabel="Outdoor wet-bulb (°C)")
ax[0].legend(); ax[0].axhline(0, color="0.6", lw=.8); ax[1].axhline(0, color="0.6", lw=.8); fig.tight_layout(); save(fig, "E7_joint.png")
md += [f"\n### E7 · joint HX + tower-approach control vs current rule (C3, W0, 60% load, $0.10/kWh, ${PWm3:.1f}/m³ consumed)\n",
       "| T_wb | rule: elec saved (W/kW) | rule: water | joint: a (K) | joint: elec saved | joint: water | cost saved vs rule (%) |", "|---:|---:|---:|---:|---:|---:|---:|"]
for t in (2, 5, 8, 10, 11, 12):
    i = int(np.argmin(abs(T7 - t))); f_ = lambda b_: (1e3 * (off7[0][i] - b_["P"][i]) / q7, 100 * (b_["W"][i] / off7[2][i] - 1))
    (re, rw_), (je, jw) = f_(R7), f_(J7)
    md.append(f"| {t} | {re:.1f} | {rw_:+.1f}% | {J7['a'][i]:.0f} | {je:.1f} | {jw:+.1f}% | {100*(1-J7['c'][i]/R7['c'][i]):.2f} |")
assert np.all(J7["c"] <= R7["c"] * (1 + 1e-9)), "joint control must never cost more than the rule"
hx_hi = float(T[o3[4]["f_hx"] > 0].max())                    # band where the 4 K HX loses electricity (E1b)
band = (T7 >= xo) & (T7 <= hx_hi); dom_rule = ((off7[0] - R7["P"]) < 0) & (R7["W"] > off7[2])
md += ["", f"Max electricity saving any approach can reach at {xo:.1f}–{hx_hi:.1f} °C: {max(1e3*(off7[0][band]-modes(q7+0*T7[band], T7[band]+5, T7[band], a_)[1][0]).max()/q7 for a_ in APPS):.1f} W/kW",
       "\n| load | effective water price ($/m³) | HX used up to, rule (°C) | HX used up to, joint (°C) | cost saved by joint, mean over HX hours (%) |", "|---:|---:|---:|---:|---:|"]
for lf in (.3, .6, .9):
    for pw in (3.5, 13.5, 50.):
        R_, _ = best(lf * CAPS["tower"], T7, pw, (4.,)); J_, _ = best(lf * CAPS["tower"], T7, pw, APPS)
        up = lambda b_: f"{T7[b_['a'] > 0].max():.1f}" if np.any(b_["a"] > 0) else "–"; on_ = J_["a"] > 0
        md.append(f"| {100*lf:.0f} | {pw:.1f} | {up(R_)} | {up(J_)} | {100*np.mean(1 - J_['c'][on_] / R_['c'][on_]):.2f} |")

# ---------- E8: rule vs joint over the 10 days: fixed schedule (physics only) and re-optimized ----------
md += ["\n### E8 · 10 days, rule vs joint control (reference P3-W0-C3)\n", "| day | fixed schedule: energy | water | cost | re-optimized: energy | water | cost | HX hours rule / joint |", "|---|---:|---:|---:|---:|---:|---:|---|"]
def fixed(ns, d, hh):                                  # re-score a stored schedule with the rule and with joint control
    tdb_, twb_ = ns["use"](d)
    args = (hh.x.values, hh.train.values, hh.tower_share.values, 3, 0, 3, tdb_, twb_); out = []
    for apps in ((4.,), APPS):
        ns["APP_OPTS"] = apps; f = ns["flows"](*args); out.append((f["P_fac"].sum(), f["V_cons"].sum(), f["cost"].sum()))
    ns["APP_OPTS"] = (4.,); return out
sys.argv = ["cooling_sim.py", "--real", "--tower-only"]; MR = {"__name__": "cooling_sim"}; exec(src[:src.index("# Simulate and store results")], MR)
for path, ns in ((SYN, M), (NYC, MR)):
    hr = pd.read_csv(path / "cooling_sim_hourly.csv"); hr = hr[hr.combo == REF]
    hj = pd.read_csv(path / "joint" / "cooling_sim_hourly.csv"); hj = hj[hj.combo == REF]
    for d in hr.day.unique():
        a_, b_ = hr[hr.day == d], hj[hj.day == d]; (e0, w0, c0), (e1, w1, c1) = fixed(ns, d, a_)
        pc = lambda x1, x0: f"{100*(x1/x0-1):+.2f}%"
        md.append(f"| {d} | {pc(e1,e0)} | {pc(w1,w0)} | {pc(c1,c0)} | {pc(b_.P_fac.sum(), a_.P_fac.sum())} | {pc(b_.V_cons.sum(), a_.V_cons.sum())} | "
                  f"{pc(b_.cost.sum(), a_.cost.sum())} | {int((a_.f_hx > 0).sum())} / {int((b_.f_hx > 0).sum())} |")

# Off-site water and CO2: see offsite_accounting.py -> my_docs_md/Results/offsite_accounting.md (EIA plant data; authoritative).
md += ["\n### Off-site water and CO2\n", "See [offsite_accounting.md](offsite_accounting.md) (offsite_accounting.py, EIA-based). The older Macknick-median estimate was removed.\n"]

(Path("my_docs_md/Results") / "tower_only_experiments_E1-E8.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
