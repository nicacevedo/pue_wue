"""Min-operator-cost scheduling through the 3-layer chain of 'Power & Water Models - merged.md',
for every combination of model complexity (M1-M3) per layer, on 3 weather days:
   1. load x -> P_IT        2. tower heat Q_rej -> water        3. heat -> P_cool
Cooling: tower (water-cooled chiller + cooling tower, water-side free cooling) and air (air-cooled chiller with a
free-cooling coil: dry, no water), 50/50 by capacity
(total 1.2 x peak heat). The tower's share of heat is an hourly decision, limited by each plant's capacity:
the power-water trade-off, driven by the electricity price vs the water price (tariffs + scarcity value).
Facility power = IT (servers, GPU nodes, network/storage) + cooling + electrical losses + fixed site load.
M0 additions ('Data Center Modeling' / 'Network-Based' notes): deferrable work arrives over time with a
max delay (S1-S3); facility power limit P_DC <= P_DC_MAX (E1); water split into intake / consumption /
discharge (W1); fixed + proportional non-IT load (E1: a_E + b_E E_IT); operator cost C = electricity + water.
Jobs (each with its own arrivals and max delay, M0 S1-S3): CPU web and GPU LLM inference (delay 0), CPU batch,
and GPU LLM training (gang-scheduled on the A100/MI210 pools, checkpointable: on/off per hour).
Hardware: CPU Intel/AMD/Ampere; GPU inference L4/L40/4070/GPU06; GPU training A100/MI210.
Inputs (weather, price, arrivals) are illustrative hourly profiles, not traces. Each combo picks its own schedule (exact DP) and reports its predicted flows, plus the realized flows
when that schedule is scored with the reference chain P3-W3-C3.
Run: python cooling_sim.py (simulate + plot) | python cooling_sim.py --plot (redraw from stored CSVs).
--real: one day per date from 'Real Traces for Simulation/historical_inputs_2024.csv' (NYC, Mon-Fri May 13-17 2024:
Open-Meteo weather, NYISO N.Y.C. day-ahead price + delivery adder, Azure LLM conv. tokens -> GPU inference load,
Bitbrains CPU -> CPU web load); trace shapes rescaled to the synthetic load ranges; outputs in Sim_figs/test/.
--real --sweep: price adder (0-0.24 $/kWh) x installed tower/air capacity (25/50/75 % tower), all 27 combos;
regret = extra cost of a combo's schedule scored with P3-W3-C3 vs P3-W3-C3's own optimum -> Sim_figs/test/sweep*.
Outputs (Sim_figs/): cooling_sim_totals.csv, cooling_sim_hourly.csv, cooling_sim_frontier.csv (all combos, per device);
figures: inputs.png (assumptions), <day>_operation.png (reference day), <day>_models.png (model detail),
frontier.png (power-water trade-off, workload fixed, reference models).
"""
import itertools, sys
from matplotlib.lines import Line2D
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

H = np.arange(24)
REAL = "--real" in sys.argv
OUT = Path("Sim_figs/test" if REAL else "Sim_figs"); OUT.mkdir(exist_ok=True)
cyc = lambda m, a, peak=15: m + a * np.cos(2 * np.pi * (H - peak) / 24)
DAYS = {"hot-dry": (cyc(33, 8), cyc(19, 2)),              # (T_db, T_wb) degC; hourly, so up to ~5 C beyond
        "hot-humid": (cyc(31, 4), cyc(25, 1.5)),          # the USGS monthly-mean fit range
        "mild": (cyc(13, 5), cyc(8, 2))}
PRICE = np.array([.10]*6 + [.12, .16, .16, .10] + [.05]*5 + [.08, .14] + [.24]*4 + [.18, .12, .12])  # $/kWh
C_WD, C_DIS = 2.0, 2.5                                    # $/m3 water intake, $/m3 discharge (sewer); assumed
C_SCARCE = 10.      # $/m3 consumed: scarcity value of water in a stressed basin; assumed (swept for the frontier)
SPLIT = np.linspace(0, 1, 11)                             # tower share of heat: hourly decision
FRONT = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 15, 20, 30, 50, 100]   # water scarcity values ($/m3) for the frontier

# ---- Workload (M0 S1-S3): per job type, hourly arrivals lambda_t and max delay D (h).
#      Done by end of hour t: >= arrivals through t-D (deadline) and <= arrivals through t (no work before it arrives);
#      everything is done by the end of the day (horizon). Delay-tolerant batch: same-day; training: a long-running
#      job that may pause up to 4 h/day (demand-response style); checkpoint/restart overhead (minutes) neglected.
bump = lambda c, w: np.exp(-(np.minimum(abs(H - c), 24 - abs(H - c)) / w)**2 / 2)   # daily bump at hour c, width w
unit = lambda v: v / v.sum()
JOBS = {"CPU web":       (.30 + .08 * bump(13, 4) + .10 * bump(10, 1.5) + .10 * bump(20, 2), 0),  # CPU fleet load
        "CPU batch":     (3.6 * (.5 * unit(bump(18, 1.5)) + .5 * unit(bump(1, 1.5))), 12),     # CPU fleet-load-h
        "GPU inference": (.30 + .40 * bump(21, 2.5), 0),          # inference-pool load (MFU / max MFU)
        "GPU training":  (np.r_[20, np.zeros(23)], 23)}           # queued work, pool-hours at full MFU: >= 20 of 24 h
# Illustrative workload classes: web = broad day, morning/evening peaks; inference = flat + evening peak;
# batch = after hours + overnight; training = pre-existing long-running job.
BASE, Q_INF = JOBS["CPU web"][0], JOBS["GPU inference"][0]   # delay 0: served on arrival
# Per-day inputs: (T_db, T_wb, price, CPU web load, GPU inference load). Synthetic days share price and loads.
if REAL:   # real traces: shape from the trace, level mapped (min-max over all days) onto the synthetic load range
    R = pd.read_csv(Path("Real Traces for Simulation/historical_inputs_2024.csv"))
    fit = lambda v, ref: ref.min() + np.ptp(ref) * (v - v.min()) / np.ptp(v)
    R["web"], R["inf"] = fit(R.cpu_util_bitbrains, BASE), fit(R.gpu_tokens_per_h, Q_INF)
    ADDER = .06   # $/kWh delivery + retail charges on top of NYISO wholesale; assumed (swept with --sweep)
    real_days = lambda a: {d: (g.T_db_C.values, g.T_wb_C.values, g.lbmp_USD_per_kWh.values + a, g.web.values,
                               g.inf.values) for d, g in R.groupby(R.time_local.str[:10])}
    DAYS = real_days(ADDER)
else:
    DAYS = {k: (tdb, twb, PRICE, BASE, Q_INF) for k, (tdb, twb) in DAYS.items()}
DX = .005                                                 # DP step for CPU batch
XMAX = .80          # max CPU fleet load: 20% headroom for tail-latency SLOs and N+1 failover (planning target)
P_DC_MAX = 2550.    # kW facility limit (grid/UPS); scenario value, ~ the least that keeps all 27 combos feasible

# ---- Layer 1: P_IT. Per hardware type: (count, P_max kW, [idle kW], M1 / M2 / M3 coefficients as fractions of P_max).
#      CPU: median per-server fits, SPECpower runs >= 2020 by vendor (Intel 231, AMD 161, Ampere 6 runs).
#      GPU: median per-sweep fits on active points of the LLM-training benchmark (48-72 sweeps per GPU); idle (no
#      job) is a separate measured constant (idle -> batch-1 jump). Fixed placement: load is balanced within a pool.
CPU = {"Intel":  (900, .655, [.2299, .7104], [.2762, .3963, .2765], [.2497, 1.0553, .2623, .4607]),
       "AMD":    (900, .420, [.2687, .7095], [.2525, .8053, -.1177], [.1934, 1.8615, .5036, .1114]),
       "Ampere": (150, .209, [.4554, .5209], [.4631, .5042, .0829], [.4460, .7982, .3884, .2451])}
GPU_INF = {"L4":    (1024, .0703, .0166, [.9331, .0674], [.9278, .1285, -.0487], [.9212, .1631, .1065, -.0488]),
           "L40":   (512, .3157, .0369, [.6493, .3840], [.6153, .5885, -.1769], [.6272, .4366, .5118, -.2120]),
           "4070":  (256, .1933, .0157, [.5377, .4768], [.5243, .4972, -.0113], [.5437, .2818, .5348, -.0477]),
           "GPU06": (256, .2034, .0201, [.6040, .4147], [.5812, .7223, -.2556], [.5953, .2517, .6786, -.3096])}
GPU_TR = {"A100":   (1024, .3138, .0484, [.6139, .4216], [.5891, .5632, -.1904], [.6023, .3062, .6286, -.2247]),
          "MI210":  (512, .1510, .0420, [.4422, .5255], [.4662, .2254, .2411], [.4552, .5690, .2192, .2964])}
HOST = 1.5                                                # GPU node / GPU power (host CPUs, memory, NICs, fans)
NET = .07                                                 # network + storage IT power, fraction of server/node power
LOSS_PDU, LOSS_UPS, LOSS_TX = .02, .03, .015  # PDU (IT only, in hall); UPS (IT + PDU, UPS rooms cooled by the
                                              # plant); transformers (all loads, outdoors): fractions of what they carry
P_FIX = 30.         # kW fixed site load: lighting, offices, controls, security (own HVAC: not on the cooling plant)

def frac(x, m, c):                                           # M1 linear, M2 curvature, M3 kink at 10% + curvature
    a, u = c[m - 1], np.clip(x - .1, 0, None)
    if m == 1: return a[0] + a[1] * x
    if m == 2: return a[0] + a[1] * x + a[2] * x**2
    return a[0] + a[1] * np.minimum(x, .1) + a[2] * u + a[3] * u**2

def pools(x, g, m):                                       # kW per hardware type; x CPU load, g training on (0/1)
    q = Q_INF.reshape(-1, *[1] * (np.ndim(x) - 1))
    return {**{k: n * pm * frac(x, m, c) for k, (n, pm, *c) in CPU.items()},
            **{k: HOST * n * pm * frac(q, m, c) for k, (n, pm, _, *c) in GPU_INF.items()},
            **{k: HOST * n * np.where(g, pm * frac(1., m, c), idle) for k, (n, pm, idle, *c) in GPU_TR.items()}}

def p_it(x, g, m):                                        # kW (CPU, GPU)
    d = pools(x, g, m)
    return sum(d[k] for k in CPU), sum(d[k] for k in {**GPU_INF, **GPU_TR})

# ---- Layer 2: evaporation W(Q_rej). USGS tower plants (93,676 plant-months), fit per kW of plant capacity so
#      intercept/weather terms scale; centered at WB 10.43, DB 14.81. Fit WAPE 12.4 / 4.9 / 2.0 %.
def evap(Q, cap, m, tdb, twb):                            # L/h; 0 when the tower rejects no heat, never < 0
    wb, db = twb - 10.43, tdb - 14.81
    W = {1: -.00095 * cap + 1.12522 * Q,
            2: cap * (.00779 - .01321 * wb + .02073 * db) + 1.10926 * Q,
            3: cap * (-.00055 + .00019 * wb + .00003 * db) + Q * (1.12032 - .02378 * wb + .03601 * db)}[m]
    return np.where(Q > 0, np.maximum(W, 0), 0.)
COC = 4                                                   # cycles: intake = evap*C/(C-1), discharge = evap/(C-1)

# ---- Layer 3: P_cool = chillers + pumps + fans.  M1 constant COP; M2 + weather-dependent COP;
#      M3 + staged chillers with part load (EIR(PLR), min PLR), free cooling (tower: wet-bulb; air coil: dry-bulb),
#      cubic tower fan. Tower rejection (load + compressor heat) <= CAP_REJ. Condenser water floats at T_wb + approach,
#      so hot weather shows up as lower COP; max T_wb + approach here (30.5 C) stays below chillers' max ECWT (~32 C).
CHWS, DT, APP, RNG, HX = 12., 6., 4., 5., 1.5             # degC: CHW supply, CHW dT, tower approach, CW range, HX
APP_DRY, K_DRY = 5., .02                                  # free-cooling coil approach (K); its fan kW/kW free-cooled
N_CH, PLR_MIN = 4, .25                                    # chillers per plant (equal size); min part load per chiller
COP_REF = {"tower": 6.1, "air": 2.9}                      # AHRI ratings (air includes condenser fans)
T_C_REF = {"tower": 37., "air": 47.}                      # condensing temp at rating (ECWT 29.4 / 35 C, CHWS 6.7)
EIR = (.0637, .5849, .3528)                               # EnergyPlus-style EIR(PLR)
K_CHW = 200e3 / (4.18e6 * DT * .7)                        # CHW pump kW/kW heat     (V dp / eta)
K_CW = 150e3 / (4.18e6 * RNG * .7)                        # condenser pump kW/kW rejected
K_AIR = 400 / (1.2 * 1006 * 12 * .65)                     # data-hall fans kW/kW heat
FAN = .01                                                 # tower fan kW/kW rejection capacity
CAP = 1.2 * (1 + NET) * (1 + LOSS_PDU) * (1 + LOSS_UPS) * sum(p_it(1., 1, 3)).max()  # cooling capacity (kW th)
def design(tf):                                           # installed tower share of cooling capacity; total fixed
    global CAPS, CAP_REJ
    CAPS = {"tower": tf * CAP, "air": (1 - tf) * CAP}; CAP_REJ = CAPS["tower"] * (1 + 1 / COP_REF["tower"])
design(.5)

def cop(t, m, tdb, twb):
    if m == 1: return COP_REF[t] + 0 * tdb
    carnot = lambda Te, Tc: (Te + 273.15) / (Tc - Te)
    Tc = twb + APP + RNG + 2 if t == "tower" else tdb + 12
    return COP_REF[t] * carnot(CHWS - 2, np.maximum(Tc, 25)) / carnot(4.7, T_C_REF[t])

def chain(Q, s, mc, tdb, twb):                            # heat to the plant kW, tower share s; returns kW, ok
    Qs = {"tower": s * Q, "air": (1 - s) * Q}
    # free-cooled share of each plant's heat: return water (CHWS + DT) pre-cooled toward wet-bulb / dry-bulb
    free = {"tower": np.clip((CHWS + DT - (twb + APP + HX)) / DT, 0, 1),
            "air": np.clip((CHWS + DT - (tdb + APP_DRY)) / DT, 0, 1)} if mc == 3 else {"tower": 0, "air": 0}
    Pch = {}
    for t in CAPS:
        Qc = Qs[t] * (1 - free[t])
        c = cop(t, mc, tdb, twb)
        if mc < 3: Pch[t] = Qc / c; continue
        n = np.ceil(Qc / (CAPS[t] / N_CH) - 1e-9)        # staging: chillers on, load shared equally
        plr = np.maximum(Qc / np.maximum(n, 1) / (CAPS[t] / N_CH), PLR_MIN)   # below min: false load / cycling
        Pch[t] = n * CAPS[t] / N_CH / c * (EIR[0] + EIR[1] * plr + EIR[2] * plr**2)
    Qrej = Qs["tower"] + Pch["tower"]                     # tower rejects its load + compressor heat
    fan = FAN * CAP_REJ * (Qrej / CAP_REJ)**(3 if mc == 3 else 1)
    ok = (Qs["tower"] <= CAPS["tower"]) & (Qs["air"] <= CAPS["air"]) & (Qrej <= CAP_REJ)
    Pc = Pch["tower"] + Pch["air"] + K_CW * Qrej + fan + K_DRY * Qs["air"] * free["air"] + (K_CHW + K_AIR) * Q
    return Pc, Qrej, ok

def flows(x, g, s, mp, mw, mc, tdb, twb, cs=C_SCARCE):    # hourly kW and m3/h, plus operator cost $/h
    nd = max(map(np.ndim, (x, g, s)))
    b = lambda a: a.reshape(-1, *[1] * (nd - 1))          # broadcast hourly series over a decision grid
    tdb, twb = b(tdb), b(twb)
    Pcpu, Pgpu = p_it(x, g, mp); P = (Pcpu + Pgpu) * (1 + NET)
    Q = P * (1 + LOSS_PDU) * (1 + LOSS_UPS)               # heat to the plant: IT + PDU + UPS losses
    Pc, Qr, ok = chain(Q, s, mc, tdb, twb)
    Pf = (Q + Pc + P_FIX) * (1 + LOSS_TX)                 # facility power at the utility meter
    Pel = Pf - P - Pc                                     # electrical losses + fixed site load
    Vc = evap(Qr, CAP_REJ, mw, tdb, twb) / 1e3
    Vwd, Vdis = Vc * COC / (COC - 1), Vc / (COC - 1)
    cost = b(PRICE) * Pf + C_WD * Vwd + C_DIS * Vdis + cs * Vc
    return dict(P_CPU=Pcpu, P_GPU=Pgpu, P_NET=P - Pcpu - Pgpu, P_IT=P, P_cool=Pc, P_other=Pel, P_fac=Pf,
                V_cons=Vc, V_wd=Vwd, V_dis=Vdis, V_thermo=Qr * 3.6 / 2430, cost=cost, ok=ok)  # all-latent bound

def bounds(job, step):                                    # cumulative-done window per hour, in DP steps
    lam, D = JOBS[job]; c = np.round(np.cumsum(lam) / step).astype(int)
    lo = np.r_[np.zeros(D, int), c[:len(c) - D]]; lo[-1] = c[-1]   # all done by end of day
    return lo, c
LO, HI = bounds("CPU batch", DX); LO_T, HI_T = bounds("GPU training", 1)
S, H_TR = HI[-1], HI_T[-1]
def plan(cost):                       # exact DP; state = (CPU batch done, training hours done); cost[t, k, g]
    V = np.full((S + 1, H_TR + 1), np.inf); V[0, 0] = 0; args = []
    s, h = np.arange(S + 1), np.arange(H_TR + 1)
    for t, c in enumerate(cost):
        best, arg = np.full_like(V, np.inf), np.zeros(V.shape, int)
        for k, g in itertools.product(range(min(len(c), S + 1)), (0, 1)):
            v = np.full_like(V, np.inf); v[k:, g:] = V[:S + 1 - k, :H_TR + 1 - g] + c[k, g]
            arg = np.where(v < best, 2 * k + g, arg); best = np.minimum(best, v)
        best[(s < LO[t]) | (s > HI[t])] = np.inf
        best[:, (h < LO_T[t]) | (h > HI_T[t])] = np.inf
        V = best; args.append(arg)
    if not np.isfinite(V[S, H_TR]): return None             # infeasible: deadlines vs load/power/cooling caps
    ks, gs, i, j = [], [], S, H_TR
    for arg in reversed(args):
        k, g = divmod(arg[i, j], 2); ks.append(k); gs.append(g); i -= k; j -= g
    return np.array(ks[::-1]), np.array(gs[::-1])

# decision grid: (hour, CPU batch step k, training on g, tower share s)
xg = (BASE[:, None] + DX * np.arange(round((XMAX - BASE.min()) / DX) + 1))[:, :, None, None]
over = xg > XMAX + 1e-9; xg = np.minimum(xg, XMAX)
gg, sg = np.array([0, 1])[None, None, :, None], SPLIT[None, None, None, :]

def use(day):                                             # set that day's price, loads and DP grid; return weather
    global PRICE, BASE, Q_INF, xg, over
    tdb, twb, PRICE, BASE, Q_INF = DAYS[day]
    xg = (BASE[:, None] + DX * np.arange(round((XMAX - BASE.min()) / DX) + 1))[:, :, None, None]
    over = xg > XMAX + 1e-9; xg = np.minimum(xg, XMAX)
    return tdb, twb

def solve(mp, mw, mc, tdb, twb, cs=C_SCARCE):             # best split per (t, k, g), then DP over time
    G = flows(xg, gg, sg, mp, mw, mc, tdb, twb, cs)
    c = np.where(over | ~G["ok"] | (G["P_fac"] > P_DC_MAX), np.inf, G["cost"])
    kg = plan(c.min(axis=3))
    if kg is None: return None
    k, g = kg
    return BASE + DX * k, g, SPLIT[c.argmin(axis=3)[H, k, g]]

# Simulate and store results (Sim_figs/*.csv), or with --plot only redraw figures from the stored results.
def regret(T):     # % extra cost of each schedule, scored with P3-W3-C3, vs P3-W3-C3's own optimum; NaN if infeasible
    T["feasible"] = (T.real_h_over_cap == 0) & (T.real_h_over_cool_cap == 0)
    ref = T.real_cost.xs("P3-W3-C3", level="combo").reindex(T.index.get_level_values("day")).values
    T["regret_pct"] = (100 * (T.real_cost / ref - 1)).where(T.feasible)
    return T

if "--sweep" in sys.argv:   # scenarios (real inputs): price adder x installed tower/air capacity; reference re-optimized
    assert REAL, "--sweep needs --real"
    rows = []
    for adder, tf in itertools.product([0, .06, .12, .18, .24], [.25, .5, .75]):
        design(tf); DAYS.update(real_days(adder)); T = []
        for dname, (mp, mw, mc) in itertools.product(DAYS, itertools.product((1, 2, 3), repeat=3)):
            tdb, twb = use(dname); sol = solve(mp, mw, mc, tdb, twb)
            row = dict(adder=adder, tower_cap=tf, day=dname, combo=f"P{mp}-W{mw}-C{mc}", solved=sol is not None)
            if sol:
                x, g, sp = sol; f, r = flows(x, g, sp, mp, mw, mc, tdb, twb), flows(x, g, sp, 3, 3, 3, tdb, twb)
                row.update(E_fac=f["P_fac"].sum() / 1e3, V_cons=f["V_cons"].sum(), real_cost=r["cost"].sum(),
                           real_E_fac=r["P_fac"].sum() / 1e3, real_V_cons=r["V_cons"].sum(),
                           tower_share=(sp * f["P_IT"]).sum() / f["P_IT"].sum(),
                           real_h_over_cap=int((r["P_fac"] > P_DC_MAX + 1e-6).sum()), real_h_over_cool_cap=int((~r["ok"]).sum()))
            T.append(row)
        rows.append(regret(pd.DataFrame(T).set_index(["day", "combo"])).reset_index())
    Sw = pd.concat(rows); Sw.to_csv(OUT / "sweep.csv", index=False)
    ref = Sw[Sw.combo == "P3-W3-C3"].groupby(["tower_cap", "adder"])
    allc = Sw.groupby(["tower_cap", "adder"])
    Sm = pd.DataFrame(dict(E_MWh=ref.real_E_fac.sum(), water_m3=ref.real_V_cons.sum(), tower_share=ref.tower_share.mean(),
                           regret_max_pct=allc.regret_pct.max(), regret_median_pct=allc.regret_pct.median(),
                           infeasible=allc.feasible.apply(lambda v: int((~v).sum()))))
    Sm.to_csv(OUT / "sweep_summary.csv")
    pd.set_option("display.width", 200)
    print("Sweep, 5 days (May 13-17 2024). Reference P3-W3-C3: energy, water, tower share; all 27 combos: regret\n"
          "(feasible schedules) and infeasible combo-days (of 135):\n"); print(Sm.round(2).to_string())
    fig, ax = plt.subplots(1, 3, figsize=(15, 3.8))
    for tf, d in Sm.groupby(level="tower_cap"):
        a = d.index.get_level_values("adder"); lab = f"tower {tf:.0%} / air {1 - tf:.0%}"
        ax[0].plot(a, d.water_m3, "o-", label=lab); ax[1].plot(a, d.E_MWh, "o-", label=lab)
        ax[2].plot(a, d.regret_max_pct, "o-", label=lab)
    for a, t in zip(ax, ["Water consumed, 5 days (m³), P3-W3-C3", "Facility energy, 5 days (MWh), P3-W3-C3",
                         "Max regret, feasible schedules (%)"]):
        a.set(title=t, xlabel="Price adder on NYISO wholesale ($/kWh)"); a.grid(alpha=.3); a.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(OUT / "sweep.png", dpi=120); sys.exit()

if "--plot" in sys.argv:
    Hd, F = pd.read_csv(OUT / "cooling_sim_hourly.csv"), pd.read_csv(OUT / "cooling_sim_frontier.csv")
else:
    hourly, tot, sched = [], [], {}
    for dname, (mp, mw, mc) in itertools.product(DAYS, itertools.product((1, 2, 3), repeat=3)):
        tdb, twb = use(dname)
        sol = solve(mp, mw, mc, tdb, twb); assert sol, f"infeasible: {dname} P{mp}-W{mw}-C{mc}"
        x, g, sp = sol; sched[dname, mp, mw, mc] = x, g
        f, r = flows(x, g, sp, mp, mw, mc, tdb, twb), flows(x, g, sp, 3, 3, 3, tdb, twb)
        name = f"P{mp}-W{mw}-C{mc}"
        hourly.append(pd.DataFrame(dict(day=dname, combo=name, hour=H, x=x, train=g, tower_share=sp, **f,
                                        **{f"P_{k}": v for k, v in pools(x, g, mp).items()},
                                        E_cum=np.cumsum(f["P_fac"]) / 1e3, Vcons_cum=np.cumsum(f["V_cons"]))))
        tot.append(dict(day=dname, combo=name, cost=f["cost"].sum(), E_fac=f["P_fac"].sum() / 1e3,
                        peak_kW=f["P_fac"].max(), PUE=f["P_fac"].sum() / f["P_IT"].sum(),
                        tower_share=(sp * f["P_IT"]).sum() / f["P_IT"].sum(),
                        evap_vs_thermo=f["V_cons"].sum() / f["V_thermo"].sum(),
                        evap_vs_thermo_hmax=(f["V_cons"] / np.maximum(f["V_thermo"], 1e-9)).max(),
                        V_wd=f["V_wd"].sum(), V_cons=f["V_cons"].sum(), V_dis=f["V_dis"].sum(),
                        WUE_cons=1e3 * f["V_cons"].sum() / f["P_IT"].sum(),
                        real_cost=r["cost"].sum(), real_E_fac=r["P_fac"].sum() / 1e3, real_peak_kW=r["P_fac"].max(),
                        real_V_cons=r["V_cons"].sum(), real_h_over_cap=int((r["P_fac"] > P_DC_MAX + 1e-6).sum()),
                        real_h_over_cool_cap=int((~r["ok"]).sum())))

    Hd = pd.concat(hourly); Hd.to_csv(OUT / "cooling_sim_hourly.csv", index=False)
    T = regret(pd.DataFrame(tot).set_index(["day", "combo"])); T.to_csv(OUT / "cooling_sim_totals.csv")
    pd.set_option("display.width", 220)
    print("SCENARIO results (illustrative inputs; water response fitted to USGS power-plant towers, not DC meters).\n"
          "Reference P3-W3-C3 by day ($, MWh, kW, m3; WUE L/kWh_IT); evap_vs_thermo = water / all-latent evaporation\n"
          "(Q_rej / h_fg): ~0.7-1.0 typical; >1 possible in hot-dry air (air sensible heat also evaporates water).\n")
    print(T.xs("P3-W3-C3", level="combo")[["cost", "E_fac", "peak_kW", "PUE", "tower_share", "V_wd", "V_cons", "V_dis", "WUE_cons",
                                           "evap_vs_thermo", "evap_vs_thermo_hmax"]].round(2).to_string())
    print("\nAll 27 combos: predicted E_fac (MWh) and V_cons (m3); real_cost = $ of that schedule under P3-W3-C3\n"
          "(decision quality). real_h_over_cap (hours above facility limit) max over all:",
          T.real_h_over_cap.max(), "\n")
    print(T[["E_fac", "V_cons", "real_cost"]].unstack("day").swaplevel(axis=1).sort_index(axis=1, level=0, sort_remaining=False)
          .round(2).to_string())

    # (3) Cooling frontier: workload schedule fixed (from the run above), only the hourly tower share re-optimized
    #     as the water scarcity price rises. Predicted by each combo; real_* = same decisions scored with P3-W3-C3.
    fr = []
    for dname, (mp, mw, mc), cs in itertools.product(DAYS, itertools.product((1, 2, 3), repeat=3),
                                                     FRONT):
        tdb, twb = use(dname)
        x, g = sched[dname, mp, mw, mc]
        G = flows(x[:, None], g[:, None], SPLIT[None, :], mp, mw, mc, tdb, twb, cs)
        sp = SPLIT[np.where(~G["ok"] | (G["P_fac"] > P_DC_MAX), np.inf, G["cost"]).argmin(axis=1)]
        f, r = flows(x, g, sp, mp, mw, mc, tdb, twb, cs), flows(x, g, sp, 3, 3, 3, tdb, twb, cs)
        fr.append(dict(day=dname, combo=f"P{mp}-W{mw}-C{mc}", mp=mp, mw=mw, mc=mc, scarcity=cs,
                       E_fac=f["P_fac"].sum() / 1e3, V_cons=f["V_cons"].sum(),
                       tower_share=(sp * f["P_IT"]).sum() / f["P_IT"].sum(),
                       real_E_fac=r["P_fac"].sum() / 1e3, real_V_cons=r["V_cons"].sum()))
    F = pd.DataFrame(fr); F.to_csv(OUT / "cooling_sim_frontier.csv", index=False)
    print("\nCooling frontier, reference P3-W3-C3, schedule fixed (scarcity $/m3 on top of tariffs); all combos in CSV:\n")
    print(F[(F.combo == "P3-W3-C3") & F.scarcity.isin([0, 2, 5, 10, 50])].set_index(["day", "scarcity"])[["E_fac", "V_cons", "tower_share"]].round(2).to_string())

show = ["P3-W3-C3", "P1-W3-C3", "P2-W3-C3", "P3-W1-C3", "P3-W2-C3", "P3-W3-C1", "P3-W3-C2"]
save = lambda fig, name: (fig.tight_layout(), fig.savefig(OUT / name, dpi=120), plt.close(fig))

# (1) Inputs: arrivals, price, weather.
fig, ax = plt.subplots(1, 3, figsize=(15, 3.8))
if REAL:   # all days end to end
    t = np.arange(24 * len(DAYS)); cat = lambda i: np.concatenate([v[i] for v in DAYS.values()])
    ax[0].step(t, cat(3), where='mid', color='C0', label='CPU web (Bitbrains)')
    ax[0].step(t, cat(4), where='mid', color='C4', label='GPU inference (Azure LLM)')
    ax[0].step(t, np.tile(JOBS['CPU batch'][0], len(DAYS)), where='mid', color='C1', label='CPU batch (synthetic, same each day)')
    ax[0].set_title('Arrivals (pool load)', loc='left'); ax[0].legend(fontsize=8)
    ax[1].step(t, cat(2), where='mid', color='k'); ax[1].set_title('Electricity price ($/kWh), NYISO N.Y.C. + adder', loc='left')
    ax[2].plot(t, cat(0), 'C3', label='T_db'); ax[2].plot(t, cat(1), 'C3--', label='T_wb')
    ax[2].set_title('Weather (°C), New York', loc='left'); ax[2].legend(fontsize=8)
    for a in ax: a.set_xlabel(f'Hour from {next(iter(DAYS))} 00:00 local'); a.set_xticks(t[::24]); a.grid(alpha=.3)
    save(fig, 'inputs.png')
else:
    for j, c in [("CPU web", "C0"), ("CPU batch", "C1"), ("GPU inference", "C4")]:
        ax[0].step(H, JOBS[j][0], where="mid", color=c, label=j)
    ax[0].plot([], [], color="C2", label=f"GPU training: {JOBS['GPU training'][0].sum():.0f} h queued at 0 h")
    ax[0].set_title("Arrivals (pool load)", loc="left"); ax[0].legend(fontsize=8)
    ax[1].step(H, PRICE, where="mid", color="k"); ax[1].set_title("Electricity price ($/kWh)", loc="left")
    for (dname, (tdb, twb, *_)), c in zip(DAYS.items(), ["C3", "C0", "C2"]):
        ax[2].plot(H, tdb, color=c, label=f"{dname} T_db"); ax[2].plot(H, twb, color=c, ls="--", label=f"{dname} T_wb")
    ax[2].set_ylim(0, 55); ax[2].set_title("Weather (°C)", loc="left"); ax[2].legend(fontsize=7, ncol=3, loc="upper left")
    for a in ax: a.set_xlabel("Hour"); a.grid(alpha=.3)
    save(fig, "inputs.png")

# (2) Reference operation per day: deadlines, power by group, water and tower share.
JC = {"CPU batch": "C1", "GPU training": "C2"}
for dname in DAYS:
    r = Hd[(Hd.day == dname) & (Hd.combo == "P3-W3-C3")]; use(dname)
    fig, ax = plt.subplots(1, 3, figsize=(15, 3.8), sharex=True)
    for j, done in [("CPU batch", r.x.values - BASE), ("GPU training", r.train.values)]:
        lo, hi = bounds(j, 1e-9)
        ax[0].step(H, lo / hi[-1], where="post", color=JC[j], ls=":")
        ax[0].step(H, np.cumsum(done) / done.sum(), where="post", color=JC[j], lw=2, label=j)
    ax[0].legend(handles=ax[0].get_legend_handles_labels()[0] + [Line2D([], [], color="k", lw=2, label="done"),
                 Line2D([], [], color="k", ls=":", label="due")], fontsize=8)
    ax[0].set_title("Deferrable work: done vs due", loc="left")
    ax[1].stackplot(H, r.P_CPU, r.P_GPU, r.P_cool, r.P_NET + r.P_other, step="mid",
                    colors=["C0", "C2", "0.6", "0.85"], labels=["CPU", "GPU", "cooling", "other"])
    ax[1].axhline(P_DC_MAX, color="k", ls=":", lw=1); ax[1].set_ylim(0, 1.25 * P_DC_MAX)
    ax[1].set_title("Facility power (kW)", loc="left"); ax[1].legend(fontsize=8, ncol=4, loc="upper left")
    ax[2].bar(H, r.tower_share, color="C9", alpha=.4, label="tower share"); ax[2].set_ylim(0, 1.3)
    t = ax[2].twinx(); t.plot(H, r.V_cons, "b-", lw=2, label="water (m³/h)"); t.set_ylim(0, 1.3 * Hd.V_cons.max())
    ax[2].set_title("Water and tower share", loc="left")
    ax[2].legend(handles=ax[2].get_legend_handles_labels()[0] + t.get_legend_handles_labels()[0], fontsize=8,
                 ncol=2, loc="upper left")
    for a in ax: a.set_xlabel("Hour"); a.grid(alpha=.3)
    save(fig, f"{dname}_operation.png")

# (3) Model detail per day: reference P3-W3-C3 vs one layer simplified at a time.
for dname in DAYS:
    fig, ax = plt.subplots(2, 2, figsize=(12, 7), sharex=True)
    for n in show:
        d = Hd[(Hd.day == dname) & (Hd.combo == n)]
        for a, col in zip(ax.flat, ["P_fac", "V_cons", "E_cum", "Vcons_cum"]):
            a.plot(H, d[col], color="k" if n == show[0] else None, lw=2.5 if n == show[0] else 1.2, label=n)
    ax[0, 0].axhline(P_DC_MAX, color="k", ls=":", lw=1)
    for a, t in zip(ax.flat, ["Power (kW)", "Water (m³/h)", "Energy, cumulative (MWh)", "Water, cumulative (m³)"]):
        a.set_title(t, loc="left"); a.grid(alpha=.3)
    for a in ax[1]: a.set_xlabel("Hour")
    ax[0, 0].legend(fontsize=8, ncol=2)
    save(fig, f"{dname}_models.png")

# (4) Power-water frontier, reference models, workload fixed: change vs the $0 water-value point.
fig, ax = plt.subplots(1, len(DAYS), figsize=(4 * len(DAYS) + 1, 4.2), sharex=True, sharey=True, layout="constrained")
for a, dname in zip(ax, DAYS):
    d = F[(F.day == dname) & (F.combo == "P3-W3-C3")].set_index("scarcity")
    dW, dE = d.V_cons[0] - d.V_cons, d.E_fac - d.E_fac[0]
    a.plot(dW, dE, "k-", lw=1.5, zorder=1)
    sc = a.scatter(dW[::-1], dE[::-1], c=np.arange(len(FRONT))[::-1], cmap="viridis", s=28, zorder=2)  # low $ on top
    for cs, lab, off in [(0, "low ($0)", (6, 4)), (10, "ref. ($10)", (6, -12)), (50, "high ($50)", (-72, 4))]:
        a.annotate(lab, (dW[cs], dE[cs]), xytext=off, textcoords="offset points")
    a.set(title=dname, xlabel="Water saved (m³/day)"); a.grid(alpha=.3); a.margins(x=.15, y=.12)
ax[0].set_ylabel("Extra energy (MWh/day)")
cb = fig.colorbar(sc, ax=ax, ticks=range(len(FRONT)), pad=.01); cb.ax.set_yticklabels([f"${v:g}" for v in FRONT])
cb.set_label("Water scarcity value ($/m³ consumed)")
ax[0].annotate("higher water value →\nless tower → more electricity", xy=(.97, .05), xycoords="axes fraction",
               ha="right", fontsize=9)
fig.savefig(OUT / "frontier.png", dpi=120); plt.close(fig)   # no tight_layout: colorbar spans all panels
