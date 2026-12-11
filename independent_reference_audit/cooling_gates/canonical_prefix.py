import itertools, sys
from matplotlib.lines import Line2D
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = np.arange(24)
REAL = "--real" in sys.argv
TOWER_ONLY = "--tower-only" in sys.argv
JOINT = "--joint-tower" in sys.argv
OUT = Path("Sim_figs/test" if REAL else "Sim_figs") / ("tower_only" if TOWER_ONLY else "") / ("joint" if JOINT else "")
OUT.mkdir(parents=True, exist_ok=True)
cyc = lambda m, a, peak=15: m + a * np.cos(2 * np.pi * (H - peak) / 24)
DAYS = {"hot-dry": (cyc(33, 8), cyc(19, 2)),
        "hot-humid": (cyc(31, 4), cyc(25, 1.5)),
        "mild": (cyc(13, 5), cyc(8, 2)),
        "shoulder": (cyc(18, 4), cyc(12, 1.5)),
        "cold": (cyc(3, 4), cyc(0, 2))}
PRICE = np.array([.10]*6 + [.12, .16, .16, .10] + [.05]*5 + [.08, .14] + [.24]*4 + [.18, .12, .12])
C_WD, C_DIS = 2.0, 2.5
C_SCARCE = 10.
SPLIT = np.array([1.]) if TOWER_ONLY else np.linspace(0, 1, 11)
FRONT = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 15, 20, 30, 50, 100]
bump = lambda c, w: np.exp(-(np.minimum(abs(H - c), 24 - abs(H - c)) / w)**2 / 2)
unit = lambda v: v / v.sum()
JOBS = {"CPU web":       (.30 + .08 * bump(13, 4) + .10 * bump(10, 1.5) + .10 * bump(20, 2), 0),
        "CPU batch":     (3.6 * (.5 * unit(bump(18, 1.5)) + .5 * unit(bump(1, 1.5))), 12),
        "GPU inference": (.30 + .40 * bump(21, 2.5), 0),
        "GPU training":  (np.r_[20, np.zeros(23)], 23)}
BASE, Q_INF = JOBS["CPU web"][0], JOBS["GPU inference"][0]
if REAL:
    R = pd.read_csv(Path("Real Traces for Simulation/historical_inputs_2024.csv"))
    fit = lambda v, ref: ref.min() + np.ptp(ref) * (v - v.min()) / np.ptp(v)
    R["web"], R["inf"] = fit(R.cpu_util_bitbrains, BASE), fit(R.gpu_tokens_per_h, Q_INF)
    ADDER = .06
    real_days = lambda a: {d: (g.T_db_C.values, g.T_wb_C.values, g.lbmp_USD_per_kWh.values + a, g.web.values,
                               g.inf.values) for d, g in R.groupby(R.time_local.str[:10])}
    DAYS = real_days(ADDER)
else:
    DAYS = {k: (tdb, twb, PRICE, BASE, Q_INF) for k, (tdb, twb) in DAYS.items()}
REF_M, REF = (3, 0, 3), "P3-W0-C3"
COMBOS = list(itertools.product((1, 2, 3), (0, 1, 2, 3), (1, 2, 3))) \
         + [(p, 4, 3) for p in (1, 2, 3)]
DX = .005
XMAX = .80
P_DC_MAX = 2550.
CPU = {"Intel":  (900, .655, [.2299, .7104], [.2762, .3963, .2765], [.2497, 1.0553, .2623, .4607]),
       "AMD":    (900, .420, [.2687, .7095], [.2525, .8053, -.1177], [.1934, 1.8615, .5036, .1114]),
       "Ampere": (150, .209, [.4554, .5209], [.4631, .5042, .0829], [.4460, .7982, .3884, .2451])}
GPU_INF = {"L4":    (1024, .0703, .0166, [.9331, .0674], [.9278, .1285, -.0487], [.9212, .1631, .1065, -.0488]),
           "L40":   (512, .3157, .0369, [.6493, .3840], [.6153, .5885, -.1769], [.6272, .4366, .5118, -.2120]),
           "4070":  (256, .1933, .0157, [.5377, .4768], [.5243, .4972, -.0113], [.5437, .2818, .5348, -.0477]),
           "GPU06": (256, .2034, .0201, [.6040, .4147], [.5812, .7223, -.2556], [.5953, .2517, .6786, -.3096])}
GPU_TR = {"A100":   (1024, .3138, .0484, [.6139, .4216], [.5891, .5632, -.1904], [.6023, .3062, .6286, -.2247]),
          "MI210":  (512, .1510, .0420, [.4422, .5255], [.4662, .2254, .2411], [.4552, .5690, .2192, .2964])}
HOST = 1.5
K_GPU = {"inf": 1., "train": 1., "idle": 1.}
NET = .07
LOSS_PDU, LOSS_UPS, LOSS_TX = .02, .03, .015
P_FIX = 30.
def frac(x, m, c):
    a, u = c[m - 1], np.clip(x - .1, 0, None)
    if m == 1: return a[0] + a[1] * x
    if m == 2: return a[0] + a[1] * x + a[2] * x**2
    return a[0] + a[1] * np.minimum(x, .1) + a[2] * u + a[3] * u**2
def pools(x, g, m):
    q = Q_INF.reshape(-1, *[1] * (np.ndim(x) - 1))
    return {**{k: n * pm * frac(x, m, c) for k, (n, pm, *c) in CPU.items()},
            **{k: K_GPU["inf"] * HOST * n * pm * frac(q, m, c) for k, (n, pm, _, *c) in GPU_INF.items()},
            **{k: HOST * n * np.where(g, K_GPU["train"] * pm * frac(1., m, c), K_GPU["idle"] * idle)
               for k, (n, pm, idle, *c) in GPU_TR.items()}}
def p_it(x, g, m):
    d = pools(x, g, m)
    return sum(d[k] for k in CPU), sum(d[k] for k in {**GPU_INF, **GPU_TR})
BR_L, BR_DB, BR_WB = np.linspace(.05, 1, 12), np.arange(-4., 47., 2.), np.arange(-6., 33., 1.)
TW_MIN = 18.
HX_FORCE = None
TW_MAX = 32.
APP_OPTS = (2., 3., 4., 5., 6., 7., 8., 10.) if "--joint-tower" in sys.argv else (4.,)
def braun_table(control, fmin, floor=TW_MIN, app=4.):
    app = 4. if control == "fan_max" else app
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
TOWER_CTL = "setpoint"
def braun_op(Q, cap, tdb, twb, ctl=None, econ=False, app=4.):
    if np.any(econ):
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
braun = lambda Q, cap, tdb, twb, ctl=None, econ=False, app=4.: braun_op(Q, cap, tdb, twb, ctl, econ, app)[0]
W4_B, K_W4 = (1.115, .0113, -.0025, -.280, .0592), 1.119
def evap(Q, cap, m, tdb, twb, econ=False, app=4.):
    if m == 0: return np.where(Q > 0, braun(np.maximum(Q, 0), cap, tdb, twb, None, econ, app), 0.)
    if m == 4:
        f = braun_op(np.maximum(Q, 1e-9), cap, tdb, twb, None, econ, app)[1]
        D = tdb - np.minimum(twb, tdb)
        lam = W4_B[0] + W4_B[1] * twb + W4_B[2] * D + W4_B[3] * f + W4_B[4] * f * D
        return np.where(Q > 0, np.maximum(Q * lam / K_W4, 0), 0.)
    wb, db = twb - 10.43, tdb - 14.81
    W = {1: -.00095 * cap + 1.12522 * Q,
            2: cap * (.00779 - .01321 * wb + .02073 * db) + 1.10926 * Q,
            3: cap * (-.00055 + .00019 * wb + .00003 * db) + Q * (1.12032 - .02378 * wb + .03601 * db)}[m]
    return np.where(Q > 0, np.maximum(W, 0), 0.)
COC = 4
CHWS, DT, APP, RNG, HX = 12., 6., 4., 5., 1.5
APP_DRY, K_DRY = 5., .02
N_CH, PLR_MIN = 4, .25
COP_REF = {"tower": 6.1, "air": 2.9}
T_C_REF = {"tower": 37., "air": 47.}
EIR = (.0637, .5849, .3528)
CURVES = {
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
CHILLER = {"tower": "vsd", "air": "air"}
T_CD_DES = {"tower": 29.44, "air": 35.}
CHWS_CLAMP = False
STAGING = "optimal"
DP_HX = 0.
PLAN_MARGIN = 0.
CYCLING = True
def pm(k):
    return PLAN_MARGIN.get(k, 0.) if isinstance(PLAN_MARGIN, dict) else PLAN_MARGIN
CONV = {"T": 0., "V": 0.}
RCP = 4180.
DP_CHW, DP_CW, F_MIN, P_EXP = 200., 150., .3, 0
ETA_H, ETA_M = .70, .93
K_AIR = .4 / (1.2 * 1.006 * 12 * .65)
FAN = .01
if TOWER_ONLY:
    LOSS_PDU = LOSS_UPS = LOSS_TX = K_AIR = P_FIX = DP_CHW = 0.
def peak_it():
    global Q_INF
    q, Q_INF = Q_INF, JOBS["GPU inference"][0]
    try: return sum(p_it(1., 1, 3)).max()
    finally: Q_INF = q
P_IT_PEAK = peak_it()
CAP_MULT = 1.2
def design(tf):
    global CAP, CAPS, CAP_REJ, V_CHW_DES, V_CW_DES
    gain = lambda dp, dT: 1 / (1 - dp / (ETA_H * RCP * dT))
    CAP = CAP_MULT * (1 + NET) * (1 + LOSS_PDU) * (1 + LOSS_UPS) * (1 + K_AIR) * gain(DP_CHW, DT) * P_IT_PEAK
    V_CHW_DES = CAP / (RCP * DT)
    CAPS = {"tower": tf * CAP, "air": (1 - tf) * CAP}
    CAP_REJ = CAPS["tower"] * (1 + 1 / COP_REF["tower"]) * gain(DP_CW, RNG)
    V_CW_DES = CAP_REJ / (RCP * RNG)
TF = 1. if TOWER_ONLY else .5; design(TF)
def loop(Qin, dT, dp_des, v_des):
    dp = lambda V: dp_des * (V / v_des)**P_EXP
    V = Qin / (RCP * dT)
    for _ in range(4):
        V0, V = V, np.maximum(F_MIN * v_des, (Qin + V * dp(V) / ETA_H) / (RCP * dT))
    return V, V * dp(V) / ETA_H, np.abs(V - V0) / np.maximum(V, 1e-12)
def cop(t, m, tdb, twb, tw=None, rng=RNG):
    if m == 1: return COP_REF[t] + 0 * tdb
    carnot = lambda Te, Tc: (Te + 273.15) / (Tc - Te)
    Tc = (twb + APP if tw is None else tw) + rng + 2 if t == "tower" else tdb + 12
    return COP_REF[t] * carnot(CHWS - 2, np.maximum(Tc, 25)) / carnot(4.7, T_C_REF[t])
biq = lambda c, x, y: c[0] + c[1] * x + c[2] * x**2 + c[3] * y + c[4] * y**2 + c[5] * x * y
quad = lambda c, r: c[0] + c[1] * r + c[2] * r**2
def curve_set(t):
    return CURVES[CHILLER[t] if CHILLER[t] != "carnot" else ("vsd" if t == "tower" else "air")]
def t_cd(t, tcd):
    lo, hi = curve_set(t)["y"]; return np.clip(tcd, lo, hi)
def x_chw(t):
    return min(CHWS, curve_set(t)["x"][1]) if CHWS_CLAMP else CHWS
def cap_ratio(t, tcd):
    c = curve_set(t)["capft"]; return biq(c, x_chw(t), t_cd(t, tcd)) / biq(c, x_chw(t), T_CD_DES[t])
def chiller(t, Qc, c, mc, tcd=None):
    if mc < 3: return Qc / c
    if CAPS[t] == 0: return 0 * Qc
    cap = CAPS[t] / N_CH * cap_ratio(t, tcd)
    if CHILLER[t] == "carnot":
        eir, f, lo = 1 / c, (lambda r: quad(EIR, r)), PLR_MIN
    else:
        k = CURVES[CHILLER[t]]; xa, ya = k["ahri"]
        eir_ref = 1 / (COP_REF[t] * biq(k["eirft"], xa, ya) * quad(k["eirfplr"], 1.))
        eir, f, lo = eir_ref * biq(k["eirft"], x_chw(t), t_cd(t, tcd)), (lambda r: quad(k["eirfplr"], r)), k["plr_lo"]
    need = np.clip(np.ceil(Qc / cap - 1e-9), 1, N_CH)
    best = np.full(np.broadcast(Qc, cap).shape, np.inf)
    for n in range(1, N_CH + 1):
        r = Qc / (n * cap)
        P = n * cap * eir * f(np.maximum(r, lo)) * (np.minimum(r / lo, 1.) if CYCLING else 1.)
        allow = (n >= need) if STAGING == "optimal" else (n == need)
        best = np.where(allow, np.minimum(best, P), best)
    return np.where(Qc > 1e-9 * cap, best, 0.)
def chain(Q, s, mc, tdb, twb, dt=DT, hx_on=True, app=4.):
    Qs = {"tower": s * Q, "air": (1 - s) * Q}
    hx = lambda tw: np.clip((CHWS + dt - (tw + HX)) / dt, 0, 1)
    free = {"tower": hx(twb + APP) if mc >= 2 else 0 * Q,
            "air": np.clip((CHWS + dt - (tdb + APP_DRY)) / dt, 0, 1) if mc == 3 else 0 * Q}
    econ = (twb + HX < CHWS + dt) & (mc == 3) | (free["tower"] > 0) & (mc == 2)
    hx_on = np.asarray(hx_on, bool)
    econ, free["tower"] = econ & hx_on, np.where(hx_on, free["tower"], 0. * Q)
    Qc = {t: Qs[t] * (1 - free[t]) for t in Qs}
    tcd = {"tower": np.maximum(twb + APP, TW_MIN) + 0 * Q, "air": tdb + 0 * Q}
    Pch = {t: chiller(t, Qc[t], cop(t, mc, tdb, twb), mc, tcd[t]) for t in Qs}
    def tower(Pt):
        Q0 = Qs["tower"] + Pt
        Vcw, Wp, rv = loop(Q0, RNG, DP_CW + DP_HX * econ, V_CW_DES)
        Vcw = np.where(Q0 > 0, Vcw, 0.); Qr = Q0 + np.where(Q0 > 0, Wp, 0.)
        return Vcw, Qr, np.where(Q0 > 0, Wp, 0.) / ETA_M, np.where(Q0 > 0, rv, 0.)
    Vcw, Qrej, Pcw, conv_v = tower(Pch["tower"])
    conv_t = 0 * Qrej
    if mc == 3:
        for _ in range(4):
            _, _, tw = braun_op(np.maximum(Qrej, 1e-9), CAP_REJ, tdb, twb, econ=econ, app=app)
            rng = np.where(Vcw > 0, Qrej / (RCP * np.maximum(Vcw, 1e-12)), RNG)
            econ = econ & (hx(tw) > 0)
            free["tower"] = np.where(econ, hx(tw), 0.); Qc["tower"] = Qs["tower"] * (1 - free["tower"])
            tcd["tower"] = np.maximum(tw, TW_MIN)
            Pch["tower"] = chiller("tower", Qc["tower"], cop("tower", mc, tdb, twb, tcd["tower"], rng), mc, tcd["tower"])
            Vcw, Qrej, Pcw, conv_v = tower(Pch["tower"])
        tw_used, rng_used, f_used = tw, rng, free["tower"]
        _, frac, tw = braun_op(np.maximum(Qrej, 1e-9), CAP_REJ, tdb, twb, econ=econ, app=app)
        rng = np.where(Vcw > 0, Qrej / (RCP * np.maximum(Vcw, 1e-12)), RNG)
        conv_t = np.where(Qrej > 0, np.maximum.reduce([np.abs(np.maximum(tw, TW_MIN) - np.maximum(tw_used, TW_MIN)),
                                                       np.abs(rng - rng_used),
                                                       RNG * np.abs(np.where(econ, hx(tw), 0.) - f_used)]), 0.)
        fan = np.where(Qrej > 0, FAN * CAP_REJ * frac**3, 0.)
    else:
        fan, tw = FAN * Qrej, twb + APP + 0 * Qrej
    m = lambda k: 1 - pm(k)
    cap_ch = {t: CAPS[t] * (cap_ratio(t, tcd[t]) if mc == 3 and CAPS[t] > 0 else 1.) + 0 * Q for t in Qs}
    ok = (Qs["tower"] <= m("Q_wet") * CAPS["tower"]) & (Qs["air"] <= m("Q_dry") * CAPS["air"]) & (Qrej <= m("Q_rej") * CAP_REJ)
    if mc == 3:
        ok = ok & (Qc["tower"] <= m("ch") * cap_ch["tower"] + 1e-9) & (Qc["air"] <= m("ch") * cap_ch["air"] + 1e-9) \
                & ~((Qc["tower"] > 1e-6) & (tw > TW_MAX + 1e-6))
    Pdry = K_DRY * Qs["air"] * free["air"]
    Pc = Pch["tower"] + Pch["air"] + Pcw + fan + Pdry
    return Pc, Qrej, Vcw, ok, dict(P_ch_wet=Pch["tower"], P_ch_dry=Pch["air"], P_cw_pump=Pcw, P_tower_fan=fan, P_dry_fan=Pdry,
                                   T_cw=tw, Q_wet=Qs["tower"], Q_dry=Qs["air"], f_hx=free["tower"] + 0 * Q, econ=econ + 0 * Q,
                                   Qc_wet=Qc["tower"] + 0 * Q, Qc_dry=Qc["air"] + 0 * Q,
                                   cap_ch_wet=cap_ch["tower"], cap_ch_dry=cap_ch["air"], conv_T=conv_t, conv_V_cw=conv_v)
def flows(x, g, s, mp, mw, mc, tdb, twb, cs=C_SCARCE, mode=None):
    nd = max(map(np.ndim, (x, g, s)))
    b = lambda a: a.reshape(-1, *[1] * (nd - 1))
    tdb, twb = b(tdb), b(twb)
    Pcpu, Pgpu = p_it(x, g, mp); P = (Pcpu + Pgpu) * (1 + NET)
    Q = P * (1 + LOSS_PDU) * (1 + LOSS_UPS)
    Pair = K_AIR * Q
    Vchw, Wchw, conv_chw = loop(Q + Pair, DT, DP_CHW, V_CHW_DES)
    Qp = Q + Pair + Wchw
    dt = Qp / (RCP * Vchw)
    def run(hx_on, app=4.):
        Pc, Qr, Vcw, ok, d = chain(Qp, s, mc, tdb, twb, dt, hx_on, app)
        Pc = Pc + Pair + Wchw / ETA_M
        Pf = (Q + Pc + P_FIX) * (1 + LOSS_TX)
        Pel = Pf - P - Pc
        econ = d.pop("econ") > 0
        CONV["T"] = max(CONV["T"], float(np.max(np.where(ok, d["conv_T"], 0.))))
        CONV["V"] = max(CONV["V"], float(np.max(np.where(ok, np.maximum(d["conv_V_cw"], conv_chw), 0.))))
        Vc = evap(Qr, CAP_REJ, mw, tdb, twb, econ, app) / 1e3
        Vwd, Vdis = Vc * COC / (COC - 1), Vc / (COC - 1)
        cost = b(PRICE) * Pf + C_WD * Vwd + C_DIS * Vdis + cs * Vc
        return dict(P_CPU=Pcpu, P_GPU=Pgpu, P_NET=P - Pcpu - Pgpu, P_IT=P, P_cool=Pc, P_other=Pel, P_fac=Pf,
                    V_cons=Vc, V_wd=Vwd, V_dis=Vdis, V_thermo=Qr * 3.6 / 2430, cost=cost, ok=ok,
                    Q_plant=Qp, Q_rej=Qr, V_chw=3600 * Vchw, V_cw=3600 * Vcw, dT_chw=dt,
                    dT_cw=np.where(Vcw > 0, Qr / (RCP * np.maximum(Vcw, 1e-9)), 0.),
                    Q_elec=Q, P_hall_fan=Pair, W_chw_pump=Wchw, conv_V_chw=conv_chw,
                    tower_app=np.where(econ, app, np.where(app == 4., 0., -app)) + 0 * Pf, **d)
    if mc < 2:
        d = run(True); d["app_req"] = 0. * d["cost"]; return d
    if mode is not None:
        mode = np.asarray(mode, float); hx, A = mode > 0, np.where(mode == 0, 4., np.abs(mode))
        out = run(hx); out["app_req"] = mode + 0. * out["cost"]
        for a in np.unique(A):
            if a != 4.:
                d = run(hx, a); d["app_req"] = out["app_req"]; out = {k: np.where(A == a, d[k], out[k]) for k in out}
        return out
    pmax = P_DC_MAX * (1 - pm("P_fac"))
    rank = lambda d: np.where(d["ok"] & (d["P_fac"] <= pmax), d["cost"], np.where(d["ok"], 1e12 + d["cost"], np.inf))
    hf = HX_FORCE
    best = run(bool(hf)); best["app_req"] = (4. if hf else 0.) + 0. * best["cost"]
    apps = sorted(APP_OPTS, key=lambda a: (a != 4., a)) if mc == 3 else (4.,)
    cands = [(True, a) for a in apps] + [(False, a) for a in apps if a != 4.]
    if hf is not None: cands = [(h_, a) for h_, a in cands if h_ == hf and a != 4.]
    for hx_on, a in cands:
        c = run(hx_on, a); c["app_req"] = (a if hx_on else -a) + 0. * c["cost"]
        use = rank(c) < rank(best) - 1e-6
        best = {k: np.where(use, v, best[k]) for k, v in c.items()}
    return best
def bounds(job, step):
    lam, D = JOBS[job]; c = np.round(np.cumsum(lam) / step).astype(int)
    lo = np.r_[np.zeros(D, int), c[:len(c) - D]]; lo[-1] = c[-1]
    return lo, c
LO, HI = bounds("CPU batch", DX); LO_T, HI_T = bounds("GPU training", 1)
S, H_TR = HI[-1], HI_T[-1]
def plan(cost):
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
    if not np.isfinite(V[S, H_TR]): return None
    ks, gs, i, j = [], [], S, H_TR
    for arg in reversed(args):
        k, g = divmod(arg[i, j], 2); ks.append(k); gs.append(g); i -= k; j -= g
    return np.array(ks[::-1]), np.array(gs[::-1])
xg = (BASE[:, None] + DX * np.arange(round((XMAX - BASE.min()) / DX) + 1))[:, :, None, None]
over = xg > XMAX + 1e-9; xg = np.minimum(xg, XMAX)
gg, sg = np.array([0, 1])[None, None, :, None], SPLIT[None, None, None, :]
def use(day):
    global PRICE, BASE, Q_INF, xg, over
    tdb, twb, PRICE, BASE, Q_INF = DAYS[day]
    xg = (BASE[:, None] + DX * np.arange(round((XMAX - BASE.min()) / DX) + 1))[:, :, None, None]
    over = xg > XMAX + 1e-9; xg = np.minimum(xg, XMAX)
    return tdb, twb
def solve(mp, mw, mc, tdb, twb, cs=C_SCARCE):
    G = flows(xg, gg, sg, mp, mw, mc, tdb, twb, cs)
    c = np.where(over | ~G["ok"] | (G["P_fac"] > P_DC_MAX * (1 - pm("P_fac"))), np.inf, G["cost"])
    kg = plan(c.min(axis=3))
    if kg is None: return None
    k, g = kg
    return BASE + DX * k, g, SPLIT[c.argmin(axis=3)[H, k, g]]
