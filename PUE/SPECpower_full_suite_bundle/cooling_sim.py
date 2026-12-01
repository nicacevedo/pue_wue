"""Min-operator-cost scheduling through the 3-layer chain of 'my_docs_md/Power & Water Models (merged).md',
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
when that schedule is scored with the reference chain P3-W0-C3.
Run: python cooling_sim.py (simulate + plot) | python cooling_sim.py --plot (redraw from stored CSVs).
Reference C3 (Nov 27 2026): EnergyPlus Chiller:Electric:EIR curves (variable-speed centrifugal, wet; ASHRAE 90.1 air-cooled,
dry), least-power staging, temperature-dependent chiller capacity, hard 32 C condenser-water limit; robustness tests in
robustness_experiments.py; previous version in archive/before_reference_fix_2026-11-27/.
--real: one day per date from 'Real Traces for Simulation/historical_inputs_2024.csv' (NYC, Mon-Fri May 13-17 2024:
Open-Meteo weather, NYISO N.Y.C. day-ahead price + delivery adder, Azure LLM conv. tokens -> GPU inference load,
Bitbrains CPU -> CPU web load); trace shapes rescaled to the synthetic load ranges; outputs in Sim_figs/test/.
--real --sweep: price adder (0-0.24 $/kWh) x installed tower/air capacity (25/50/75 % tower), all 36 combos;
regret = extra cost of a combo's schedule scored with P3-W0-C3 vs P3-W0-C3's own optimum -> Sim_figs/test/sweep*.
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
TOWER_ONLY = "--tower-only" in sys.argv                   # all heat to the tower plant (no air plant)
JOINT = "--joint-tower" in sys.argv                     # HX hours: also choose the tower approach (APP_OPTS)
OUT = Path("Sim_figs/test" if REAL else "Sim_figs") / ("tower_only" if TOWER_ONLY else "") / ("joint" if JOINT else "")
OUT.mkdir(parents=True, exist_ok=True)
cyc = lambda m, a, peak=15: m + a * np.cos(2 * np.pi * (H - peak) / 24)
DAYS = {"hot-dry": (cyc(33, 8), cyc(19, 2)),              # (T_db, T_wb) degC; hourly, so up to ~5 C beyond
        "hot-humid": (cyc(31, 4), cyc(25, 1.5)),          # the USGS monthly-mean fit range
        "mild": (cyc(13, 5), cyc(8, 2)),
        "shoulder": (cyc(18, 4), cyc(12, 1.5)),           # economizer edge (partial / chiller switch)
        "cold": (cyc(3, 4), cyc(0, 2))}                   # full free cooling
PRICE = np.array([.10]*6 + [.12, .16, .16, .10] + [.05]*5 + [.08, .14] + [.24]*4 + [.18, .12, .12])  # $/kWh
C_WD, C_DIS = 2.0, 2.5                                    # $/m3 water intake, $/m3 discharge (sewer); assumed
C_SCARCE = 10.      # $/m3 consumed: scarcity value of water in a stressed basin; assumed (swept for the frontier)
SPLIT = np.array([1.]) if TOWER_ONLY else np.linspace(0, 1, 11)   # tower share of heat: hourly decision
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
REF_M, REF = (3, 0, 3), "P3-W0-C3"                     # reference chain: P3, physical water (Braun), C3
COMBOS = list(itertools.product((1, 2, 3), (0, 1, 2, 3), (1, 2, 3))) \
         + [(p, 4, 3) for p in (1, 2, 3)]                 # P1-P3 x W0-W3 x C1-C3, + P1-P3 x W4 x C3 (W4 needs C3's fan)
DX = .005                                                 # DP step for CPU batch
XMAX = .80          # max CPU fleet load: 20% headroom for tail-latency SLOs and N+1 failover (planning target)
P_DC_MAX = 2550.    # kW facility limit (grid/UPS); scenario value, ~ the least that keeps all 36 combos feasible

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
K_GPU = {"inf": 1., "train": 1., "idle": 1.}              # sensitivity multipliers: inference, active training, idle GPU power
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
            **{k: K_GPU["inf"] * HOST * n * pm * frac(q, m, c) for k, (n, pm, _, *c) in GPU_INF.items()},
            **{k: HOST * n * np.where(g, K_GPU["train"] * pm * frac(1., m, c), K_GPU["idle"] * idle)
               for k, (n, pm, idle, *c) in GPU_TR.items()}}

def p_it(x, g, m):                                        # kW (CPU, GPU)
    d = pools(x, g, m)
    return sum(d[k] for k in CPU), sum(d[k] for k in {**GPU_INF, **GPU_TR})

# ---- Layer 2: evaporation W(Q_rej). USGS tower plants (93,676 plant-months), fit per kW of plant capacity so
#      intercept/weather terms scale; centered at WB 10.43, DB 14.81. Fit WAPE 12.4 / 4.9 / 2.0 %.
#      W0 = physical tower (Braun 1989 e-NTU, refine_water_validation.py), ONE operating point per hour for
#      evaporation, fan airflow and leaving-water temperature (which sets the chiller's condenser temperature).
#      Tower calibrated to approach 4 C / range 5 C at T_wb 24 C, L/G 1.25. Its water flow is the simulation's
#      condenser flow: max(F_MIN, Q/cap) x design. Fan control: "setpoint" = fan holds leaving water at
#      max(T_wb + approach, TW_MIN) (the target the chiller COP assumes); in economizer hours the target is
#      max(T_wb + approach, CHWS - HX): as cold as possible, but no colder than full free cooling needs;
#      "fan_max" = fan always 100%. The approach target is 4 K, or chosen per hour (HX and chiller hours) with
#      --joint-tower: this is the tower fan decision (fan speed follows from the setpoint).
#      Table over (load fraction Q/cap, T_db, T_wb) -> (L/kWh, fan fraction, leaving water C), cached to .npy.
BR_L, BR_DB, BR_WB = np.linspace(.05, 1, 12), np.arange(-4., 47., 2.), np.arange(-6., 33., 1.)   # 1 C wet-bulb steps
TW_MIN = 18.                                              # C, min condenser water (chiller limit; = Tc floor 25 C)
HX_FORCE = None                                           # free cooling: None = chosen hourly; True/False = forced
TW_MAX = 32.                                              # C, max condenser water (chiller max ECWT): hard limit in
                                                          # chain() for every option while a wet chiller runs (C3)
APP_OPTS = (2., 3., 4., 5., 6., 7., 8., 10.) if "--joint-tower" in sys.argv else (4.,)   # approach options (K), all hours, C3
                                                          # < 4 K: more fan, colder water (reachable at part load)
def braun_table(control, fmin, floor=TW_MIN, app=4.):   # floor: min leaving-water setpoint; app: target approach (K)
    app = 4. if control == "fan_max" else app           # fan_max ignores the setpoint
    p = Path(f"Sim_figs/braun_table_{control}_fmin{fmin:.2f}" + ("" if floor == TW_MIN else f"_floor{floor:.1f}")
             + ("" if app == 4. else f"_app{app:.0f}") + "_wb1.npy")
    if p.exists(): return np.load(p)
    import refine_water_validation as rw
    cal = rw.calibrate(1.25); T = np.zeros((3, len(BR_L), len(BR_DB), len(BR_WB)))
    for (i, l), (j, db), (k, wb) in itertools.product(enumerate(BR_L), enumerate(BR_DB), enumerate(BR_WB)):
        wb = min(wb, db - .1)
        e, fan, tw = rw.braun_hour(l * rw.CAP, db, wb, 1.25, control, cal, setpoint=max(wb + app, floor),
                                   flow_frac=max(fmin, l), full=True)
        T[:, i, j, k] = e / (l * rw.CAP), fan, tw
    np.save(p, T); return T
TOWER_CTL = "setpoint"                                    # tower fan control (sensitivity: "fan_max")
def braun_op(Q, cap, tdb, twb, ctl=None, econ=False, app=4.):   # trilinear interpolation -> (L/h, fan fraction, tw C)
    # app: the hour's approach target (K), in HX and chiller hours alike; only the setpoint floor differs by mode
    if np.any(econ):                                      # economizer hours: setpoint floor CHWS - HX, not 18 C
        fl, nf = braun_op(Q, cap, tdb, twb, ctl, False, app), braun_op(Q, cap, tdb, twb, ctl, None, app)
        return tuple(np.where(econ, u, v) for u, v in zip(nf, fl))
    T, out = braun_table(ctl or TOWER_CTL, F_MIN, CHWS - HX if econ is None else TW_MIN, app), 0
    idx = [(np.clip(np.interp(v, g, np.arange(len(g))), 0, len(g) - 1.001)) for v, g in
           ((np.clip(Q / cap, BR_L[0], 1), BR_L), (tdb + 0 * Q, BR_DB), (np.minimum(twb, tdb) + 0 * Q, BR_WB))]
    i0 = [np.floor(u).astype(int) for u in idx]; w = [u - f for u, f in zip(idx, i0)]
    for a, b, c in itertools.product((0, 1), repeat=3):
        out = out + T[:, i0[0] + a, i0[1] + b, i0[2] + c] * (w[0] if a else 1 - w[0]) * (w[1] if b else 1 - w[1]) \
                  * (w[2] if c else 1 - w[2])
    return out[0] * Q, out[1], out[2]
braun = lambda Q, cap, tdb, twb, ctl=None, econ=False, app=4.: braun_op(Q, cap, tdb, twb, ctl, econ, app)[0]   # L/h

# W4: measured-tower water model with fan speed (Almeria pilot, SustainDatasetRen/water_models_extended_final.ipynb §L):
#     W/Q = b0 + b1 T_wb + b2 D + b3 f + b5 f D (L/kWh), D = T_db - T_wb, f = fan fraction. Fitted on total measured loss,
#     so divided by K_W4 = measured loss / Braun evaporation on the pilot (evaporation basis, like W0-W3). f = C3's Braun
#     airflow fraction of the same hour (assumed equal to fan frequency fraction). Used with C3 only (C1/C2: no fan state).
W4_B, K_W4 = (1.115, .0113, -.0025, -.280, .0592), 1.119
def evap(Q, cap, m, tdb, twb, econ=False, app=4.):        # L/h; 0 when the tower rejects no heat, never < 0
    if m == 0: return np.where(Q > 0, braun(np.maximum(Q, 0), cap, tdb, twb, None, econ, app), 0.)
    if m == 4:
        f = braun_op(np.maximum(Q, 1e-9), cap, tdb, twb, None, econ, app)[1]   # same tower state as C3's fan and COP
        D = tdb - np.minimum(twb, tdb)
        lam = W4_B[0] + W4_B[1] * twb + W4_B[2] * D + W4_B[3] * f + W4_B[4] * f * D
        return np.where(Q > 0, np.maximum(Q * lam / K_W4, 0), 0.)
    wb, db = twb - 10.43, tdb - 14.81
    W = {1: -.00095 * cap + 1.12522 * Q,
            2: cap * (.00779 - .01321 * wb + .02073 * db) + 1.10926 * Q,
            3: cap * (-.00055 + .00019 * wb + .00003 * db) + Q * (1.12032 - .02378 * wb + .03601 * db)}[m]
    return np.where(Q > 0, np.maximum(W, 0), 0.)
COC = 4                                                   # cycles: intake = evap*C/(C-1), discharge = evap/(C-1)

# ---- Layer 3: P_cool = chillers + pumps + fans (economizer used only in hours where it lowers electricity + water
#      cost, flows()).  M1 constant COP; M2 + weather-dependent COP and tower economizer
#      (HX share from T_wb + approach); M3 + manufacturer chiller curves (CURVES: capacity and EIR vs temperature,
#      EIR vs part load) with least-power staging, economizer share from the Braun leaving water, air-coil free
#      cooling (dry-bulb), cubic tower fan. Limits: tower rejection (load + compressor heat) <= CAP_REJ; C3 also
#      chiller capacity at the hour's temperatures and condenser water <= TW_MAX whenever a wet chiller runs.
CHWS, DT, APP, RNG, HX = 12., 6., 4., 5., 1.5             # degC: CHW supply, CHW dT, tower approach, CW range, HX
APP_DRY, K_DRY = 5., .02                                  # free-cooling coil approach (K); its fan kW/kW free-cooled
N_CH, PLR_MIN = 4, .25                                    # chillers per plant (equal size); min part load per chiller
COP_REF = {"tower": 6.1, "air": 2.9}                      # AHRI ratings (air includes condenser fans)
T_C_REF = {"tower": 37., "air": 47.}                      # condensing temp at rating (ECWT 29.4 / 35 C, CHWS 6.7)
EIR = (.0637, .5849, .3528)                               # generic EIR(PLR), used only by the "carnot" variant
# C3 chillers: EnergyPlus Chiller:Electric:EIR curves (equipment_curves/; doc 'Chiller to Flow to Heat to Power.md' §C3).
#   capacity per chiller  cap(T) = CAPS/N_CH * CAPFT(T_chw, T_cd) / CAPFT(T_chw, T_CD_DES)       (derates when hotter)
#   power per chiller     P = cap(T) * EIR_ref * EIRFT(T_chw, T_cd) * EIRFPLR(max(PLR, PLR_lo)),  PLR = Q_c / (n cap(T))
#   T_chw = CHWS (curve extrapolated from its 8.9-10 C limit, ~2.7 %/K COP); T_cd = water entering the condenser
#   (tower water, >= TW_MIN) or outdoor dry-bulb, clamped to the curve range (EnergyPlus convention; air-cooled
#   head-pressure control below 12.7 C). EIR_ref sets COP = COP_REF at the AHRI full-load rating point, so the variants
#   share the rated efficiency and differ only in how COP changes with lift and load. Biquadratic:
#   c0 + c1 x + c2 x^2 + c3 y + c4 y^2 + c5 x y (x = T_chw, y = T_cd, deg C); EIRFPLR: c0 + c1 r + c2 r^2.
CURVES = {   # capft, eirft, eirfplr, T_cd range y and T_chw range x of the fit (C), min part-load ratio, AHRI rating, source
    "vsd":   dict(capft=(.4007341, .001148568, .0001049504, .05574667, -.001646131, .0013232),
                  eirft=(.6287646, -.03024605, .0006137016, .01805826, .0001640653, -.0001113802),
                  eirfplr=(.09299787, .3244475, .5818753), y=(12.78, 35.), x=(4.44, 8.89), plr_lo=.10, ahri=(6.67, 29.44),
                  src="EnergyPlus Chillers.idf: Trane CVHE 1442kW/6.61COP/VSD (variable-speed centrifugal)"),
    "vanes": dict(capft=(.1785912, -.05900023, -.0005946963, .09297889, -.002841024, .004974221),
                  eirft=(.524511, -.02850126, .000803472, .01893133, .0001151629, -.00009340642),
                  eirfplr=(.2619878, .2393605, .4988306), y=(12.78, 35.), x=(4.44, 8.89), plr_lo=.10, ahri=(6.67, 29.44),
                  src="EnergyPlus Chillers.idf: York YT 1055kW/5.96COP/Vanes (constant-speed centrifugal)"),
    "air":   dict(capft=(1.0433825, .0407073, .0004506, -.0041514, -.0000886, -.0003467),
                  eirft=(.5961915, -.0099496, .0007888, .0004506, .0004875, -.0007623),
                  eirfplr=(.141, .655, .203), y=(12.7, 51.67), x=(5., 10.), plr_lo=PLR_MIN, ahri=(6.67, 35.),
                  src="ASHRAE 90.1-2010 Path A air-cooled chiller curve, >150 tons (OpenStudio-Standards; a code-baseline"
                      " curve from Dick Lord's 2010 study, not one manufacturer's machine)")}
CHILLER = {"tower": "vsd", "air": "air"}   # C3 equipment; "carnot" = previous Carnot-scaled COP x generic EIR(PLR)
T_CD_DES = {"tower": 29.44, "air": 35.}    # design condenser-side temperature (C): nameplate capacity holds here
CHWS_CLAMP = False    # True: curves held at the top of their fitted T_chw range (no extrapolation to CHWS = 12 C)
STAGING = "optimal"   # chillers on = the count with the least power ("sequential": add one only when all are full)
DP_HX = 0.            # kPa extra condenser-pump head in free-cooling hours (plate HX); sensitivity 0-70 kPa
PLAN_MARGIN = 0.      # planning margin: a plan keeps every limit at (1 - margin) x limit (evaluation: margin 0);
                      # a dict {"P_fac", "Q_wet", "Q_dry", "Q_rej", "ch"} tightens only the named limits (targeted margin)
CYCLING = True        # below the min part-load ratio (= min unloading ratio for these chillers) the chiller cycles on/off:
                      # power = P(PLR_min) x PLR / PLR_min (EnergyPlus Chiller:Electric:EIR); False = false load at PLR_min
def pm(k):                                                # planning margin on limit k
    return PLAN_MARGIN.get(k, 0.) if isinstance(PLAN_MARGIN, dict) else PLAN_MARGIN
CONV = {"T": 0., "V": 0.}   # largest last-pass change over every candidate evaluated (all modes, approaches, splits)
# Water loops: CHW supply held at its setpoint (CHWS); design dT (DT, RNG) is the MAX dT. Flow follows heat,
# V = Q/(rho cp dT_design), but never below F_MIN x design flow (chiller min evaporator/condenser flow), so at low
# load the actual dT = Q/(rho cp V) falls below design. dp = dp_design (V/V_design)^P_EXP (P_EXP 0: constant-pressure
# control; 2: no static head, affinity law). Pump shaft power V dp / ETA_H ends up as heat in the water (CHW pump ->
# Q_plant, CW pump -> Q_rej); pump kW = shaft / ETA_M; motor losses go to plant-room air.
RCP = 4180.                                               # rho cp of water, kJ/(m3 K)
DP_CHW, DP_CW, F_MIN, P_EXP = 200., 150., .3, 0          # kPa, kPa, min flow frac., dp law
ETA_H, ETA_M = .70, .93                                   # pump hydraulic (V dp / shaft) and motor efficiencies
K_AIR = .4 / (1.2 * 1.006 * 12 * .65)                     # data-hall fans kW/kW IT heat (400 Pa, air dT 12 K);
                                                          # facility air handlers: all their power heats the hall air
FAN = .01                                                 # tower fan kW/kW rejection capacity, at 100% airflow
if TOWER_ONLY:   # simplified boundary: IT + cooling plant (chiller, tower-water pump, tower fan); no electrical losses,
    LOSS_PDU = LOSS_UPS = LOSS_TX = K_AIR = P_FIX = DP_CHW = 0.   # hall fans, CRAH-water pump or fixed site load
def peak_it():                                            # kW, servers + GPU nodes at full load, design profile
    global Q_INF
    q, Q_INF = Q_INF, JOBS["GPU inference"][0]
    try: return sum(p_it(1., 1, 3)).max()
    finally: Q_INF = q
P_IT_PEAK = peak_it()                                     # fixed design value (not the current day's load)
CAP_MULT = 1.2                                            # total cooling capacity / design peak heat
def design(tf):                                           # installed tower share of cooling capacity; total fixed
    global CAP, CAPS, CAP_REJ, V_CHW_DES, V_CW_DES
    gain = lambda dp, dT: 1 / (1 - dp / (ETA_H * RCP * dT))   # heat x pump-heat gain at design flow
    CAP = CAP_MULT * (1 + NET) * (1 + LOSS_PDU) * (1 + LOSS_UPS) * (1 + K_AIR) * gain(DP_CHW, DT) * P_IT_PEAK  # kW th
    V_CHW_DES = CAP / (RCP * DT)                          # m3/s design CHW flow (both plants share one CHW loop)
    CAPS = {"tower": tf * CAP, "air": (1 - tf) * CAP}
    CAP_REJ = CAPS["tower"] * (1 + 1 / COP_REF["tower"]) * gain(DP_CW, RNG)
    V_CW_DES = CAP_REJ / (RCP * RNG)                      # m3/s design condenser flow
TF = 1. if TOWER_ONLY else .5; design(TF)

def loop(Qin, dT, dp_des, v_des):                         # flow m3/s and pump shaft kW (into the water) for heat Qin
    dp = lambda V: dp_des * (V / v_des)**P_EXP
    V = Qin / (RCP * dT)
    for _ in range(4):                                    # flow must also carry the pump's own heat
        V0, V = V, np.maximum(F_MIN * v_des, (Qin + V * dp(V) / ETA_H) / (RCP * dT))
    return V, V * dp(V) / ETA_H, np.abs(V - V0) / np.maximum(V, 1e-12)   # + last-pass relative change

def cop(t, m, tdb, twb, tw=None, rng=RNG):                # tw: water leaving the tower; rng: actual condenser dT
    if m == 1: return COP_REF[t] + 0 * tdb
    carnot = lambda Te, Tc: (Te + 273.15) / (Tc - Te)
    Tc = (twb + APP if tw is None else tw) + rng + 2 if t == "tower" else tdb + 12   # condensing temperature
    return COP_REF[t] * carnot(CHWS - 2, np.maximum(Tc, 25)) / carnot(4.7, T_C_REF[t])

biq = lambda c, x, y: c[0] + c[1] * x + c[2] * x**2 + c[3] * y + c[4] * y**2 + c[5] * x * y
quad = lambda c, r: c[0] + c[1] * r + c[2] * r**2
def curve_set(t):                                         # curve set behind plant t (carnot: capacity from the default)
    return CURVES[CHILLER[t] if CHILLER[t] != "carnot" else ("vsd" if t == "tower" else "air")]
def t_cd(t, tcd):                                         # condenser-side temperature, clamped to the curve range
    lo, hi = curve_set(t)["y"]; return np.clip(tcd, lo, hi)
def x_chw(t):                                             # chilled-water temperature the curves are evaluated at
    return min(CHWS, curve_set(t)["x"][1]) if CHWS_CLAMP else CHWS
def cap_ratio(t, tcd):                                    # available / nameplate chiller capacity (C3 only)
    c = curve_set(t)["capft"]; return biq(c, x_chw(t), t_cd(t, tcd)) / biq(c, x_chw(t), T_CD_DES[t])

def chiller(t, Qc, c, mc, tcd=None):                      # chiller kW for cooled heat Qc; c = COP (C1, C2, carnot)
    if mc < 3: return Qc / c                              # tcd: condenser-side temperature (C3)
    if CAPS[t] == 0: return 0 * Qc                        # plant not installed
    cap = CAPS[t] / N_CH * cap_ratio(t, tcd)              # kW per chiller at this hour's temperatures
    if CHILLER[t] == "carnot":
        eir, f, lo = 1 / c, (lambda r: quad(EIR, r)), PLR_MIN
    else:
        k = CURVES[CHILLER[t]]; xa, ya = k["ahri"]
        eir_ref = 1 / (COP_REF[t] * biq(k["eirft"], xa, ya) * quad(k["eirfplr"], 1.))   # COP_REF at AHRI full load
        eir, f, lo = eir_ref * biq(k["eirft"], x_chw(t), t_cd(t, tcd)), (lambda r: quad(k["eirfplr"], r)), k["plr_lo"]
    need = np.clip(np.ceil(Qc / cap - 1e-9), 1, N_CH)     # fewest chillers that can carry Qc (all N_CH if over)
    best = np.full(np.broadcast(Qc, cap).shape, np.inf)
    for n in range(1, N_CH + 1):                          # power with n chillers on, load shared equally; below the
        r = Qc / (n * cap)                                # part-load ratio of each running chiller
        P = n * cap * eir * f(np.maximum(r, lo)) * (np.minimum(r / lo, 1.) if CYCLING else 1.)   # below lo: cycling
        allow = (n >= need) if STAGING == "optimal" else (n == need)
        best = np.where(allow, np.minimum(best, P), best)
    return np.where(Qc > 1e-9 * cap, best, 0.)            # no chiller on for round-off loads (full free cooling)

def chain(Q, s, mc, tdb, twb, dt=DT, hx_on=True, app=4.): # Q_plant kW, tower share s, actual CHW dT; hx_on: HX allowed;
                                                          # app: tower approach target, HX and chiller hours (C3)
    Qs = {"tower": s * Q, "air": (1 - s) * Q}
    # free-cooled share of each plant's heat: return water (CHWS + dt) pre-cooled toward the tower water / dry-bulb
    hx = lambda tw: np.clip((CHWS + dt - (tw + HX)) / dt, 0, 1)
    free = {"tower": hx(twb + APP) if mc >= 2 else 0 * Q,
            "air": np.clip((CHWS + dt - (tdb + APP_DRY)) / dt, 0, 1) if mc == 3 else 0 * Q}
    # economizer hours: tower setpoint T_wb + APP, no 18 C floor. C3 starts from every hour the HX could help at any
    # approach (low load / fan_max can beat T_wb + APP) and drops hours with no HX benefit at the actual tower water.
    econ = (twb + HX < CHWS + dt) & (mc == 3) | (free["tower"] > 0) & (mc == 2)
    hx_on = np.asarray(hx_on, bool)                       # scalar, or per-hour array (fixed modes)
    econ, free["tower"] = econ & hx_on, np.where(hx_on, free["tower"], 0. * Q)   # HX bypassed: chiller only
    Qc = {t: Qs[t] * (1 - free[t]) for t in Qs}
    tcd = {"tower": np.maximum(twb + APP, TW_MIN) + 0 * Q, "air": tdb + 0 * Q}   # condenser side (C3 curves)
    Pch = {t: chiller(t, Qc[t], cop(t, mc, tdb, twb), mc, tcd[t]) for t in Qs}
    def tower(Pt):                                        # condenser loop + tower for wet-chiller power Pt
        Q0 = Qs["tower"] + Pt                             # tower load + compressor heat
        Vcw, Wp, rv = loop(Q0, RNG, DP_CW + DP_HX * econ, V_CW_DES)   # + plate-HX head in free-cooling hours
        Vcw = np.where(Q0 > 0, Vcw, 0.); Qr = Q0 + np.where(Q0 > 0, Wp, 0.)   # + condenser pump work
        return Vcw, Qr, np.where(Q0 > 0, Wp, 0.) / ETA_M, np.where(Q0 > 0, rv, 0.)   # flow, Q_rej, pump kW, conv.
    Vcw, Qrej, Pcw, conv_v = tower(Pch["tower"])
    conv_t = 0 * Qrej
    if mc == 3:   # same tower operating point for COP, fan and water: Braun leaving water + actual condenser
        for _ in range(4):                                # tower water -> HX share, COP -> re-solve (fixed point)
            _, _, tw = braun_op(np.maximum(Qrej, 1e-9), CAP_REJ, tdb, twb, econ=econ, app=app)
            rng = np.where(Vcw > 0, Qrej / (RCP * np.maximum(Vcw, 1e-12)), RNG)
            econ = econ & (hx(tw) > 0)                    # no HX benefit at this tower water: back to chiller mode
            free["tower"] = np.where(econ, hx(tw), 0.); Qc["tower"] = Qs["tower"] * (1 - free["tower"])
            tcd["tower"] = np.maximum(tw, TW_MIN)
            Pch["tower"] = chiller("tower", Qc["tower"], cop("tower", mc, tdb, twb, tcd["tower"], rng), mc, tcd["tower"])
            Vcw, Qrej, Pcw, conv_v = tower(Pch["tower"])  # condenser water >= TW_MIN (head-pressure bypass valve)
        tw_used, rng_used, f_used = tw, rng, free["tower"]    # values the final COP and HX share were computed with
        _, frac, tw = braun_op(np.maximum(Qrej, 1e-9), CAP_REJ, tdb, twb, econ=econ, app=app)
        rng = np.where(Vcw > 0, Qrej / (RCP * np.maximum(Vcw, 1e-12)), RNG)
        # residual of the quantities the chiller and HX actually use: condenser water (>= TW_MIN), its range, HX share
        conv_t = np.where(Qrej > 0, np.maximum.reduce([np.abs(np.maximum(tw, TW_MIN) - np.maximum(tw_used, TW_MIN)),
                                                       np.abs(rng - rng_used),
                                                       RNG * np.abs(np.where(econ, hx(tw), 0.) - f_used)]), 0.)   # K
        fan = np.where(Qrej > 0, FAN * CAP_REJ * frac**3, 0.)
    else:
        fan, tw = FAN * Qrej, twb + APP + 0 * Qrej
    # limits: plant heat (piping, coils), tower rejection; C3 also knows the chillers' temperature-dependent capacity
    # and their max entering condenser water (TW_MAX, whenever a wet chiller runs). Plans keep (1 - PLAN_MARGIN) x limit.
    m = lambda k: 1 - pm(k)
    cap_ch = {t: CAPS[t] * (cap_ratio(t, tcd[t]) if mc == 3 and CAPS[t] > 0 else 1.) + 0 * Q for t in Qs}
    ok = (Qs["tower"] <= m("Q_wet") * CAPS["tower"]) & (Qs["air"] <= m("Q_dry") * CAPS["air"]) & (Qrej <= m("Q_rej") * CAP_REJ)
    if mc == 3:
        ok = ok & (Qc["tower"] <= m("ch") * cap_ch["tower"] + 1e-9) & (Qc["air"] <= m("ch") * cap_ch["air"] + 1e-9) \
                & ~((Qc["tower"] > 1e-6) & (tw > TW_MAX + 1e-6))
    Pdry = K_DRY * Qs["air"] * free["air"]                # dry free-cooling coil fans
    Pc = Pch["tower"] + Pch["air"] + Pcw + fan + Pdry
    return Pc, Qrej, Vcw, ok, dict(P_ch_wet=Pch["tower"], P_ch_dry=Pch["air"], P_cw_pump=Pcw, P_tower_fan=fan, P_dry_fan=Pdry,
                                   T_cw=tw, Q_wet=Qs["tower"], Q_dry=Qs["air"], f_hx=free["tower"] + 0 * Q, econ=econ + 0 * Q,
                                   Qc_wet=Qc["tower"] + 0 * Q, Qc_dry=Qc["air"] + 0 * Q,
                                   cap_ch_wet=cap_ch["tower"], cap_ch_dry=cap_ch["air"], conv_T=conv_t, conv_V_cw=conv_v)

def flows(x, g, s, mp, mw, mc, tdb, twb, cs=C_SCARCE, mode=None):   # hourly kW and m3/h, plus operator cost $/h
    # mode: None = choose HX on/off per hour (cheapest feasible); else per-hour tower approach used (0 = HX off),
    #       kept fixed (no re-choice): the complete-decision evaluation
    nd = max(map(np.ndim, (x, g, s)))
    b = lambda a: a.reshape(-1, *[1] * (nd - 1))          # broadcast hourly series over a decision grid
    tdb, twb = b(tdb), b(twb)
    Pcpu, Pgpu = p_it(x, g, mp); P = (Pcpu + Pgpu) * (1 + NET)
    Q = P * (1 + LOSS_PDU) * (1 + LOSS_UPS)               # electrical: IT + PDU + UPS losses (all become heat)
    Pair = K_AIR * Q                                      # data-hall fans
    Vchw, Wchw, conv_chw = loop(Q + Pair, DT, DP_CHW, V_CHW_DES)   # CHW flow m3/s, pump work kW
    Qp = Q + Pair + Wchw                                  # Q_plant: + hall fans + CHW pump work
    dt = Qp / (RCP * Vchw)                                # actual CHW dT (<= DT)
    def run(hx_on, app=4.):                               # cooling, power, water and cost with the HX allowed or not
        Pc, Qr, Vcw, ok, d = chain(Qp, s, mc, tdb, twb, dt, hx_on, app)
        Pc = Pc + Pair + Wchw / ETA_M                     # + hall fans + CHW pumps
        Pf = (Q + Pc + P_FIX) * (1 + LOSS_TX)             # facility power at the utility meter
        Pel = Pf - P - Pc                                 # electrical losses + fixed site load
        econ = d.pop("econ") > 0
        CONV["T"] = max(CONV["T"], float(np.max(np.where(ok, d["conv_T"], 0.))))   # every candidate, not just the chosen
        CONV["V"] = max(CONV["V"], float(np.max(np.where(ok, np.maximum(d["conv_V_cw"], conv_chw), 0.))))
        Vc = evap(Qr, CAP_REJ, mw, tdb, twb, econ, app) / 1e3   # W0: same tower control as the chain
        Vwd, Vdis = Vc * COC / (COC - 1), Vc / (COC - 1)
        cost = b(PRICE) * Pf + C_WD * Vwd + C_DIS * Vdis + cs * Vc
        return dict(P_CPU=Pcpu, P_GPU=Pgpu, P_NET=P - Pcpu - Pgpu, P_IT=P, P_cool=Pc, P_other=Pel, P_fac=Pf,
                    V_cons=Vc, V_wd=Vwd, V_dis=Vdis, V_thermo=Qr * 3.6 / 2430, cost=cost, ok=ok,  # all-latent ref.
                    Q_plant=Qp, Q_rej=Qr, V_chw=3600 * Vchw, V_cw=3600 * Vcw, dT_chw=dt,     # circulation m3/h
                    dT_cw=np.where(Vcw > 0, Qr / (RCP * np.maximum(Vcw, 1e-9)), 0.),
                    Q_elec=Q, P_hall_fan=Pair, W_chw_pump=Wchw, conv_V_chw=conv_chw,
                    tower_app=np.where(econ, app, np.where(app == 4., 0., -app)) + 0 * Pf, **d)
                    # signed approach used: +a HX ran at approach a; -a chiller only at approach a; 0 chiller only at 4 K
    if mc < 2:                                            # C1: no economizer
        d = run(True); d["app_req"] = 0. * d["cost"]; return d
    if mode is not None:                                  # HX on/off and approach fixed per hour (signed, as tower_app)
        mode = np.asarray(mode, float); hx, A = mode > 0, np.where(mode == 0, 4., np.abs(mode))
        out = run(hx); out["app_req"] = mode + 0. * out["cost"]
        for a in np.unique(A):
            if a != 4.:
                d = run(hx, a); d["app_req"] = out["app_req"]; out = {k: np.where(A == a, d[k], out[k]) for k in out}
        return out
    # economizer + tower rule: per hour, the cheapest (electricity + water cost) of HX off / on at each tower approach
    # (C3: approach options in chiller hours too = fan decision), among modes within cooling capacity AND the facility
    # power limit; if none is within the limit, fall back to the cheapest within cooling capacity (the hour stays
    # infeasible and solve() rejects it). Order: HX off at 4 K, HX on at each approach, HX off at other approaches;
    # exact ties keep the earlier candidate.
    pmax = P_DC_MAX * (1 - pm("P_fac"))
    rank = lambda d: np.where(d["ok"] & (d["P_fac"] <= pmax), d["cost"], np.where(d["ok"], 1e12 + d["cost"], np.inf))
    hf = HX_FORCE                                         # None: choose HX on/off; True/False: fixed (ablation runs)
    best = run(bool(hf)); best["app_req"] = (4. if hf else 0.) + 0. * best["cost"]   # app_req: signed approach selected
    # (condenser water <= TW_MAX is part of "ok" in chain(): a hard limit for every candidate, the 4 K default included)
    apps = sorted(APP_OPTS, key=lambda a: (a != 4., a)) if mc == 3 else (4.,)   # 4 K first: ties keep the default
    cands = [(True, a) for a in apps] + [(False, a) for a in apps if a != 4.]
    if hf is not None: cands = [(h_, a) for h_, a in cands if h_ == hf and a != 4.]   # base already covers a = 4
    for hx_on, a in cands:
        c = run(hx_on, a); c["app_req"] = (a if hx_on else -a) + 0. * c["cost"]   # tower_app: what actually ran
        use = rank(c) < rank(best) - 1e-6                 # strictly cheaper (feasible beats infeasible)
        best = {k: np.where(use, v, best[k]) for k, v in c.items()}
    return best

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
    G = flows(xg, gg, sg, mp, mw, mc, tdb, twb, cs)      # ok includes PLAN_MARGIN on the cooling limits
    c = np.where(over | ~G["ok"] | (G["P_fac"] > P_DC_MAX * (1 - pm("P_fac"))), np.inf, G["cost"])
    kg = plan(c.min(axis=3))
    if kg is None: return None
    k, g = kg
    return BASE + DX * k, g, SPLIT[c.argmin(axis=3)[H, k, g]]

# Simulate and store results (Sim_figs/*.csv), or with --plot only redraw figures from the stored results.
def regret(T):     # % extra cost of each schedule, scored with P3-W0-C3, vs P3-W0-C3's own optimum; NaN if infeasible
    T["feasible"] = (T.real_h_over_cap == 0) & (T.real_h_over_cool_cap == 0)
    ref = T.real_cost.xs(REF, level="combo").reindex(T.index.get_level_values("day")).values
    T["regret_pct"] = (100 * (T.real_cost / ref - 1)).where(T.feasible)
    if "real_cost_fixed" in T:   # complete decisions: the combo's own HX on/off kept (no reference re-choice)
        T["feasible_fixed"] = (T.real_h_over_cap_fixed == 0) & (T.real_h_over_cool_cap_fixed == 0)
        T["regret_fixed_pct"] = (100 * (T.real_cost_fixed / ref - 1)).where(T.feasible_fixed)
    return T

if "--sweep" in sys.argv:   # scenarios (real inputs): price adder x installed tower/air capacity; reference re-optimized
    assert REAL and not TOWER_ONLY, "--sweep needs --real (and varies the tower/air split: not --tower-only)"
    rows = []
    for adder, tf in itertools.product([0, .06, .12, .18, .24], [.25, .5, .75]):
        design(tf); DAYS.update(real_days(adder)); T = []
        for dname, (mp, mw, mc) in itertools.product(DAYS, COMBOS):
            tdb, twb = use(dname); sol = solve(mp, mw, mc, tdb, twb)
            row = dict(adder=adder, tower_cap=tf, day=dname, combo=f"P{mp}-W{mw}-C{mc}", solved=sol is not None)
            if sol:
                x, g, sp = sol; f, r = flows(x, g, sp, mp, mw, mc, tdb, twb), flows(x, g, sp, *REF_M, tdb, twb)
                rf = flows(x, g, sp, *REF_M, tdb, twb, mode=f["tower_app"])
                row.update(real_cost_fixed=rf["cost"].sum(), real_h_over_cap_fixed=int((rf["P_fac"] > P_DC_MAX + 1e-6).sum()),
                           real_h_over_cool_cap_fixed=int((~rf["ok"]).sum()))
                row.update(E_fac=f["P_fac"].sum() / 1e3, V_cons=f["V_cons"].sum(), real_cost=r["cost"].sum(),
                           real_E_fac=r["P_fac"].sum() / 1e3, real_V_cons=r["V_cons"].sum(),
                           tower_share=(sp * f["P_IT"]).sum() / f["P_IT"].sum(),
                           real_h_over_cap=int((r["P_fac"] > P_DC_MAX + 1e-6).sum()), real_h_over_cool_cap=int((~r["ok"]).sum()))
            T.append(row)
        rows.append(regret(pd.DataFrame(T).set_index(["day", "combo"])).reset_index())
    Sw = pd.concat(rows); Sw.to_csv(OUT / "sweep.csv", index=False)
    ref = Sw[Sw.combo == REF].groupby(["tower_cap", "adder"])
    allc = Sw.groupby(["tower_cap", "adder"])
    Sm = pd.DataFrame(dict(E_MWh=ref.real_E_fac.sum(), water_m3=ref.real_V_cons.sum(), tower_share=ref.tower_share.mean(),
                           regret_max_pct=allc.regret_pct.max(), regret_median_pct=allc.regret_pct.median(),
                           infeasible=allc.feasible.apply(lambda v: int((~v).sum()))))
    Sm.to_csv(OUT / "sweep_summary.csv")
    pd.set_option("display.width", 200)
    print("Sweep, 5 days (May 13-17 2024). Reference P3-W0-C3: energy, water, tower share; all 36 combos: regret\n"
          "(feasible schedules) and infeasible combo-days (of 180):\n"); print(Sm.round(2).to_string())
    fig, ax = plt.subplots(1, 3, figsize=(15, 3.8))
    for tf, d in Sm.groupby(level="tower_cap"):
        a = d.index.get_level_values("adder"); lab = f"tower {tf:.0%} / air {1 - tf:.0%}"
        ax[0].plot(a, d.water_m3, "o-", label=lab); ax[1].plot(a, d.E_MWh, "o-", label=lab)
        ax[2].plot(a, d.regret_max_pct, "o-", label=lab)
    for a, t in zip(ax, ["Water consumed, 5 days (m³), P3-W0-C3", "Facility energy, 5 days (MWh), P3-W0-C3",
                         "Max regret, feasible schedules (%)"]):
        a.set(title=t, xlabel="Price adder on NYISO wholesale ($/kWh)"); a.grid(alpha=.3); a.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(OUT / "sweep.png", dpi=120); sys.exit()

if "--plot" in sys.argv:
    Hd, F = pd.read_csv(OUT / "cooling_sim_hourly.csv"), pd.read_csv(OUT / "cooling_sim_frontier.csv")
else:
    hourly, tot, sched = [], [], {}
    for dname, (mp, mw, mc) in itertools.product(DAYS, COMBOS):
        tdb, twb = use(dname)
        sol = solve(mp, mw, mc, tdb, twb); assert sol, f"infeasible: {dname} P{mp}-W{mw}-C{mc}"
        x, g, sp = sol; sched[dname, mp, mw, mc] = x, g
        f, r = flows(x, g, sp, mp, mw, mc, tdb, twb), flows(x, g, sp, *REF_M, tdb, twb)
        rf = flows(x, g, sp, *REF_M, tdb, twb, mode=f["tower_app"])   # same decisions, HX choice and approach kept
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
                        real_h_over_cool_cap=int((~r["ok"]).sum()),
                        real_cost_fixed=rf["cost"].sum(), real_h_over_cap_fixed=int((rf["P_fac"] > P_DC_MAX + 1e-6).sum()),
                        real_h_over_cool_cap_fixed=int((~rf["ok"]).sum()),
                        h_hx_requested=int((f["app_req"] > 0).sum()), h_hx_run=int((f["tower_app"] > 0).sum())))

    Hd = pd.concat(hourly); Hd.to_csv(OUT / "cooling_sim_hourly.csv", index=False)
    T = regret(pd.DataFrame(tot).set_index(["day", "combo"])); T.to_csv(OUT / "cooling_sim_totals.csv")
    pd.set_option("display.width", 220)
    print("SCENARIO results (illustrative inputs; water: W0 = Braun physical tower, W1-W3 = USGS regressions; no DC meter data).\n"
          "Reference P3-W0-C3 by day ($, MWh, kW, m3; WUE L/kWh_IT); evap_vs_thermo = water / all-latent evaporation\n"
          "(Q_rej / h_fg): ~0.7-1.0 typical; >1 possible in hot-dry air (air sensible heat also evaporates water).\n")
    print(T.xs(REF, level="combo")[["cost", "E_fac", "peak_kW", "PUE", "tower_share", "V_wd", "V_cons", "V_dis", "WUE_cons",
                                           "evap_vs_thermo", "evap_vs_thermo_hmax"]].round(2).to_string())
    print("\nAll 36 combos: predicted E_fac (MWh) and V_cons (m3); real_cost = $ of that schedule under P3-W0-C3\n"
          "(decision quality). real_h_over_cap (hours above facility limit) max over all:",
          T.real_h_over_cap.max(), "\n")
    print(T[["E_fac", "V_cons", "real_cost"]].unstack("day").swaplevel(axis=1).sort_index(axis=1, level=0, sort_remaining=False)
          .round(2).to_string())

    # (3) Cooling frontier: workload schedule fixed (from the run above), only the hourly tower share re-optimized
    #     as the water scarcity price rises. Predicted by each combo; real_* = same decisions scored with P3-W0-C3.
    fr = []
    for dname, (mp, mw, mc), cs in itertools.product(DAYS, COMBOS,
                                                     FRONT):
        tdb, twb = use(dname)
        x, g = sched[dname, mp, mw, mc]
        G = flows(x[:, None], g[:, None], SPLIT[None, :], mp, mw, mc, tdb, twb, cs)
        cs_ = np.where(~G["ok"] | (G["P_fac"] > P_DC_MAX), np.inf, G["cost"])
        none = ~np.isfinite(cs_).any(axis=1)              # hours where no split is feasible under the combo's model
        sp = SPLIT[np.where(none[:, None], G["cost"], cs_).argmin(axis=1)]   # such hours: cheapest, flagged below
        f, r = flows(x, g, sp, mp, mw, mc, tdb, twb, cs), flows(x, g, sp, *REF_M, tdb, twb, cs)
        fr.append(dict(day=dname, combo=f"P{mp}-W{mw}-C{mc}", mp=mp, mw=mw, mc=mc, scarcity=cs,
                       E_fac=f["P_fac"].sum() / 1e3, V_cons=f["V_cons"].sum(),
                       tower_share=(sp * f["P_IT"]).sum() / f["P_IT"].sum(),
                       real_E_fac=r["P_fac"].sum() / 1e3, real_V_cons=r["V_cons"].sum(),
                       h_no_split=int(none.sum()),                                  # model finds no feasible split
                       real_h_violate=int((~r["ok"] | (r["P_fac"] > P_DC_MAX + 1e-6)).sum())))   # breaks P3-W0-C3 limits
    F = pd.DataFrame(fr); F.to_csv(OUT / "cooling_sim_frontier.csv", index=False)
    print("\nCooling frontier, reference P3-W0-C3, schedule fixed (scarcity $/m3 on top of tariffs); all combos in CSV:\n")
    print(F[(F.combo == REF) & F.scarcity.isin([0, 2, 5, 10, 50])].set_index(["day", "scarcity"])[["E_fac", "V_cons", "tower_share"]].round(2).to_string())

    # (4) Balance checks on the reference hours (heat, circulation, water, power, physical ranges).
    def checks(f, tdb, twb):
        rel = lambda a, b: float(np.max(np.abs(a - b) / np.maximum(np.abs(b), 1e-9)))
        on = f["Q_rej"] > 0
        return {"heat: Q_wet + Q_dry = Q_plant": rel(f["Q_wet"] + f["Q_dry"], f["Q_plant"]),
                "heat: Q_plant = IT elec. + hall fans + CHW pump work": rel(f["Q_elec"] + f["P_hall_fan"] + f["W_chw_pump"], f["Q_plant"]),
                "heat: Q_rej = Q_wet + P_ch,wet + CW pump work": rel(f["Q_wet"] + f["P_ch_wet"] + ETA_M * f["P_cw_pump"], f["Q_rej"]),
                "heat: site = Q_plant + all cooling elec. to outdoors": rel(f["Q_rej"] + f["Q_dry"] + f["P_ch_dry"] + f["P_dry_fan"]
                    + f["P_tower_fan"] + (1 - ETA_M) * (f["P_cw_pump"] + f["W_chw_pump"] / ETA_M),
                    f["Q_plant"] + f["P_cool"] - f["P_hall_fan"] - f["W_chw_pump"]),
                "circulation: V_chw rho cp dT_chw = Q_plant": rel(f["V_chw"] / 3600 * RCP * f["dT_chw"], f["Q_plant"]),
                "circulation: V_cw rho cp dT_cw = Q_rej": rel((f["V_cw"] / 3600 * RCP * f["dT_cw"])[on], f["Q_rej"][on]),
                "circulation: dT <= design, flow >= min": float(max(np.max(f["dT_chw"] - DT), np.max(f["dT_cw"] - RNG),
                    np.max(F_MIN * V_CHW_DES * 3600 - f["V_chw"]), np.max((F_MIN * V_CW_DES * 3600 - f["V_cw"])[on]), 0) > 1e-6),
                "water: withdrawal = consumption + discharge": rel(f["V_cons"] + f["V_dis"], f["V_wd"]),
                "water: discharge = consumption / (C - 1)": rel(f["V_dis"], f["V_cons"] / (COC - 1)),
                "power: P_fac = P_IT + P_cool + P_other": rel(f["P_IT"] + f["P_cool"] + f["P_other"], f["P_fac"]),
                "power: P_cool = sum of components": rel(f["P_ch_wet"] + f["P_ch_dry"] + f["P_cw_pump"] + f["P_tower_fan"]
                    + f["P_dry_fan"] + f["P_hall_fan"] + f["W_chw_pump"] / ETA_M, f["P_cool"]),
                "convergence: pump flow, last-pass change < 1e-6": float(max(np.max(f["conv_V_chw"]), np.max(f["conv_V_cw"])) > 1e-6),
                "convergence: tower-chiller temps and HX share (x range), last-pass change < 0.05 K": float(np.max(f["conv_T"]) > .05),
                "range: tower water 0.5-2.5 L/kWh, leaving water > T_wb": float(np.any(
                    ((1e3 * f["V_cons"] / np.maximum(f["Q_rej"], 1e-9)) < .5)[on] | ((1e3 * f["V_cons"] / np.maximum(f["Q_rej"], 1e-9)) > 2.5)[on]
                    | (f["T_cw"] <= twb)[on]))}
    B = pd.DataFrame({d: checks(flows(*(lambda r: (r.x.values, r.train.values, r.tower_share.values))(
            Hd[(Hd.day == d) & (Hd.combo == REF)]), *REF_M, *use(d)), *use(d)) for d in DAYS})
    B["pass"] = B.max(axis=1) < 1e-6; B.to_csv(OUT / "cooling_sim_balance_checks.csv")
    print("\nBalance checks, reference (max relative error per day; flags: 1 = violated):\n"); print(B.to_string())
    assert B["pass"].all(), "balance check failed"
    # convergence over EVERY candidate the optimizer evaluated (all combos, hours, splits, HX modes, approaches; feasible)
    pd.Series(CONV, name="max_last_pass_change").to_csv(OUT / "convergence_all_candidates.csv")
    print(f"\nConvergence, all feasible candidates evaluated: tower-chiller {CONV['T']:.4f} K, pump flow {CONV['V']:.1e} (rel.)")

    # (5) Sensitivity: reference chain re-optimized under each assumption (W3 = same schedule, USGS water).
    def scenario(name, resize=True, **kw):   # resize: plant sized to the assumption; else plant as designed (base)
        global P_IT_PEAK                       # facility power limit stays fixed either way
        old = {k: globals()[k] for k in kw}; p0 = P_IT_PEAK; globals().update(kw)
        if resize: P_IT_PEAK = peak_it()
        design(TF); rows = []
        try:
            for d in DAYS:
                tdb, twb = use(d); r0 = Hd[(Hd.day == d) & (Hd.combo == REF)]   # base schedule, new assumption:
                f0 = flows(r0.x.values, r0.train.values, r0.tower_share.values, *REF_M, tdb, twb)   # physics only
                fixed = dict(E_fac_fixed=f0["P_fac"].sum() / 1e3, V_cons_fixed=f0["V_cons"].sum(), V_wd_fixed=f0["V_wd"].sum(),
                             h_violate_fixed=int((~f0["ok"] | (f0["P_fac"] > P_DC_MAX + 1e-6)).sum()))
                sol = solve(*REF_M, tdb, twb)
                if sol is None: rows.append(dict(scenario=name, day=d, infeasible=True, **fixed)); continue
                x, g, sp = sol; f = flows(x, g, sp, *REF_M, tdb, twb)                          # + re-optimized
                w3 = evap(f["Q_rej"], CAP_REJ, 3, tdb, twb).sum() / 1e3
                rows.append(dict(scenario=name, day=d, E_fac=f["P_fac"].sum() / 1e3, E_cool=f["P_cool"].sum() / 1e3,
                                 E_tower_fan=f["P_tower_fan"].sum() / 1e3, E_pumps=(f["P_cw_pump"] + f["W_chw_pump"] / ETA_M).sum() / 1e3,
                                 V_cons=f["V_cons"].sum(), V_wd=f["V_wd"].sum(), V_dis=f["V_dis"].sum(),
                                 V_cons_W3=w3, tower_share=(sp * f["P_IT"]).sum() / f["P_IT"].sum(),
                                 L_per_kWh_rej=1e3 * f["V_cons"].sum() / f["Q_rej"].sum(), cost=f["cost"].sum(),
                                 infeasible=False, **fixed))
        finally:
            globals().update(old); P_IT_PEAK = p0; design(TF)
        return rows
    cop_x = lambda k: {t: k * v for t, v in COP_REF.items()}
    Sc = pd.DataFrame(sum([scenario("base"), scenario("min flow 40%", F_MIN=.4), scenario("pump dp ~ flow^2", P_EXP=2),
                           scenario("COP -10%", COP_REF=cop_x(.9)), scenario("COP +10%", COP_REF=cop_x(1.1)),
                           scenario("tower fan always 100%", TOWER_CTL="fan_max"), scenario("cycles C = 3", COC=3),
                           scenario("cycles C = 6", COC=6),
                           scenario("GPU node / GPU 1.3", HOST=1.3), scenario("GPU node / GPU 1.7", HOST=1.7),
                           scenario("GPU node 1.3, plant fixed", False, HOST=1.3),
                           scenario("GPU node 1.7, plant fixed", False, HOST=1.7),
                           scenario("network+storage 5%", NET=.05), scenario("network+storage 10%", NET=.10),
                           *([] if TOWER_ONLY else [scenario("hall fans -30%", K_AIR=.7 * K_AIR),
                                                    scenario("hall fans +30%", K_AIR=1.3 * K_AIR)])], []))
    Sc.to_csv(OUT / "cooling_sim_scenarios.csv", index=False)
    base = Sc[Sc.scenario == "base"].set_index("day")
    D = Sc.set_index(["scenario", "day"]).sort_index(); pct = lambda c: (100 * (D[c] / base[c].reindex(D.index.get_level_values("day")).values - 1)).round(1)
    print("\nScenarios, reference re-optimized (base values; others: % change vs base):\n")
    print(base[["E_fac", "E_cool", "E_tower_fan", "E_pumps", "V_cons", "V_wd", "V_cons_W3", "tower_share", "L_per_kWh_rej"]].round(2).to_string())
    pb = lambda c, cb: (100 * (D[c] / base[cb].reindex(D.index.get_level_values("day")).values - 1)).round(1)
    print(pd.DataFrame({"E_fac fixed": pb("E_fac_fixed", "E_fac"), "E_fac re-opt": pct("E_fac"),
                        "V_cons fixed": pb("V_cons_fixed", "V_cons"), "V_cons re-opt": pct("V_cons"),
                        "V_wd fixed": pb("V_wd_fixed", "V_wd"), "V_wd re-opt": pct("V_wd"), "tower_share": pct("tower_share"),
                        "h_violate fixed": D.h_violate_fixed, "infeasible re-opt": D.infeasible.astype(int)}).drop("base").unstack("day").to_string())
    print("(fixed = base schedule under the new assumption: physics only; re-opt = schedule re-optimized)")

show = [REF, "P1-W0-C3", "P2-W0-C3", "P3-W1-C3", "P3-W2-C3", "P3-W3-C3", "P3-W0-C1", "P3-W0-C2"]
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
    for (dname, (tdb, twb, *_)), c in zip(DAYS.items(), ["C3", "C0", "C2", "C1", "C4"]):
        ax[2].plot(H, tdb, color=c, label=f"{dname} T_db"); ax[2].plot(H, twb, color=c, ls="--", label=f"{dname} T_wb")
    ax[2].set_ylim(-5, 55); ax[2].set_title("Weather (°C)", loc="left"); ax[2].legend(fontsize=7, ncol=3, loc="upper left")
    for a in ax: a.set_xlabel("Hour"); a.grid(alpha=.3)
    save(fig, "inputs.png")

# (2) Reference operation per day: deadlines, power by group, water and tower share.
JC = {"CPU batch": "C1", "GPU training": "C2"}
for dname in DAYS:
    r = Hd[(Hd.day == dname) & (Hd.combo == REF)]; use(dname)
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

# (3) Model detail per day: reference P3-W0-C3 vs one layer simplified at a time.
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

# (4) Water-value response curve (not a Pareto frontier: the optimizer minimizes cost + scarcity value x water, with
#     time-varying prices and discrete splits), reference models, workload fixed: change vs the $0 water-value point.
#     Points whose plan has an hour with no feasible split, or breaks a reference limit, are drawn as x (not joined).
fig, ax = plt.subplots(1, len(DAYS), figsize=(4 * len(DAYS) + 1, 4.2), sharex=True, sharey=True, layout="constrained")
for a, dname in zip(ax, DAYS):
    d = F[(F.day == dname) & (F.combo == REF)].set_index("scarcity")
    dW, dE = d.V_cons[0] - d.V_cons, d.E_fac - d.E_fac[0]
    feas = (d.h_no_split == 0) & (d.real_h_violate == 0)
    a.plot(dW[feas], dE[feas], "k-", lw=1.5, zorder=1)
    sc = a.scatter(dW[feas][::-1], dE[feas][::-1], c=np.arange(len(FRONT))[feas.values][::-1], cmap="viridis", s=28,
                   vmin=0, vmax=len(FRONT) - 1, zorder=2)  # low $ on top
    if (~feas).any(): a.scatter(dW[~feas], dE[~feas], marker="x", c="#ec4647", s=30, zorder=3, label="infeasible plan")
    for cs, lab, off in [(0, "low ($0)", (6, 4)), (10, "ref. ($10)", (6, -12)), (50, "high ($50)", (-72, 4))]:
        a.annotate(lab, (dW[cs], dE[cs]), xytext=off, textcoords="offset points")
    a.set(title=dname, xlabel="Water saved (m³/day)"); a.grid(alpha=.3); a.margins(x=.15, y=.12)
ax[0].set_ylabel("Extra energy (MWh/day)")
cb = fig.colorbar(sc, ax=ax, ticks=range(len(FRONT)), pad=.01); cb.ax.set_yticklabels([f"${v:g}" for v in FRONT])
cb.set_label("Water scarcity value ($/m³ consumed)")
ax[0].annotate("higher water value →\nless tower → more electricity", xy=(.97, .05), xycoords="axes fraction",
               ha="right", fontsize=9)
fig.savefig(OUT / "frontier.png", dpi=120); plt.close(fig)   # no tight_layout: colorbar spans all panels

# (5) Reference, hourly: PUE, water per IT energy (consumed and withdrawn), circulating water per loop.
fig, ax = plt.subplots(3, 1, figsize=(10, 9.5), sharex=True)
for dname, c in zip(DAYS, ["C3", "C0", "C2", "C1", "C4"]):
    r = Hd[(Hd.day == dname) & (Hd.combo == REF)]
    ax[0].plot(H, r.P_fac / r.P_IT, c, lw=2, label=f"{dname} (day {r.P_fac.sum() / r.P_IT.sum():.2f})")
    ax[1].plot(H, 1e3 * r.V_cons / r.P_IT, c, lw=2, label=f"{dname} consumed (day {1e3 * r.V_cons.sum() / r.P_IT.sum():.2f})")
    ax[1].plot(H, 1e3 * r.V_wd / r.P_IT, c, lw=1, ls="--", label=f"{dname} withdrawn (day {1e3 * r.V_wd.sum() / r.P_IT.sum():.2f})")
    ax[2].plot(H, r.V_chw, c, lw=2, label=f"{dname} chilled water"); ax[2].plot(H, r.V_cw, c, lw=1, ls="--", label=f"{dname} condenser")
for a, t, y in zip(ax, ["Hourly PUE = facility power / IT power", "Hourly WUE = on-site water / IT energy",
                        "Circulating water (reused, not lost)"], ["PUE (-)", "WUE (L/kWh IT)", "Flow (m³/h)"]):
    a.set_title(t, loc="left"); a.set_ylabel(y); a.grid(alpha=.3); a.legend(fontsize=7, ncol=2)
ax[2].set_xlabel("Hour of day"); save(fig, "pue_wue_timeseries.png")
