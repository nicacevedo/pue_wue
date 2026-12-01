"""Robustness experiments for the corrected reference P3-W0-C3 ('my_docs_md/Robustness - Results.md').

Run from the bundle root (conda env data-center-jupyter). Each experiment writes CSVs; `figs` draws from them.
  python robustness_experiments.py physics      R1-R2  chiller curves, staging, free-cooling net saving   (~1 min)
  python robustness_experiments.py budget [syn|nyc]  R3  hard daily water budget, W0-W4 (two-plant)     (~15 min each)
  python robustness_experiments.py margin [.25|.5|.75]  R4  planning margin, NYC sweep (75 scenario-days) (~7 min each)
  python robustness_experiments.py phase        R5  facility power limit x total cooling capacity (10 days)  (~12 min)
  python robustness_experiments.py refvar       R6  seven reference configurations, all 39 combos (10 days)  (~6 min)
  python robustness_experiments.py grid [.1|.05|.02]  R7  wet/dry split step, NYC sweep                   (~5-15 min)
  python robustness_experiments.py refcomb      R6b 24 combined reference configurations (full factorial)   (~15 min)
  python robustness_experiments.py wmargin      R8a water-budget margin 0-20%, W1-W4, 10 days (10 processes) (~15 min)
  python robustness_experiments.py pmargin      R8b power/capacity margin 0-10%, 10 two-plant days          (~4 min)
  python robustness_experiments.py tmargin      R8c margin on one limit only (targeted) vs uniform           (~6 min)
  python robustness_experiments.py tablecheck   R9  Braun lookup table vs direct Braun solver                (~1 min)
  python robustness_experiments.py diagnose     R10 slack vs error, P2 by hardware, objective error, legacy C3 (~10 min)
  python robustness_experiments.py figs         figures + Robustness_figs/robustness_tables.md
Two-plant runs: 5 synthetic days + NYC May 13-17 2024 ($0.06/kWh adder, 50% tower capacity) unless noted.
Evaluation follows cooling_sim.py: a plan (b, g, s) is scored with the reference, which re-picks the HX mode and
tower approach within its limits ("re-pick"); "kept" also keeps the plan's own HX mode and approach."""
import itertools, sys
from contextlib import contextmanager
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

OUT = Path("Robustness_figs"); OUT.mkdir(exist_ok=True)
SRC = open("cooling_sim.py").read()
REF = (3, 0, 3)
name = lambda c: "P%d-W%d-C%d" % c
MARGIN_COMBOS = [(1, 0, 3), (2, 0, 3), (3, 0, 1), (3, 0, 2), (3, 3, 3)]   # one layer simplified at a time
WATER_COMBOS = [(3, 0, 3), (3, 1, 3), (3, 2, 3), (3, 3, 3), (3, 4, 3)]    # W0 (= reference) ... W4


def load(*flags, src=SRC):                                 # model part of cooling_sim.py, in its own namespace
    argv, sys.argv = sys.argv, ["cooling_sim.py", *flags]
    ns = {"__name__": "cooling_sim"}
    try: exec(compile(src[:src.index("# Simulate and store results")], "cooling_sim.py", "exec"), ns)
    finally: sys.argv = argv
    return ns


@contextmanager
def setting(ns, **kw):                                     # temporarily change model globals
    old = {k: ns[k] for k in kw}; ns.update(kw)
    try: yield
    finally: ns.update(old)


def two_plant_days():
    syn, nyc = load(), load("--real")
    return [(syn, d, "synthetic") for d in syn["DAYS"]] + [(nyc, d, "NYC") for d in nyc["DAYS"]]


def nyc_sweep(ns, tfs=(.25, .5, .75)):                     # the 75 scenario-days of cooling_sim.py --real --sweep
    for adder, tf in itertools.product([0, .06, .12, .18, .24], tfs):
        ns["design"](tf); ns["DAYS"].update(ns["real_days"](adder))
        for d in ns["DAYS"]: yield adder, tf, d


def violation(ns, r):                                      # reference flows -> violated hours, worst excess
    lim = [(r["P_fac"], ns["P_DC_MAX"]), (r["Q_wet"], ns["CAPS"]["tower"]), (r["Q_dry"], ns["CAPS"]["air"]),
           (r["Q_rej"], ns["CAP_REJ"]), (r["Qc_wet"], r["cap_ch_wet"]), (r["Qc_dry"], r["cap_ch_dry"])]
    kw = max(0., float(np.max([np.max(v - L) for v, L in lim])))
    pc = max(0., float(np.max([np.max(100 * (v - L) / L) for v, L in lim if np.all(np.asarray(L) > 0)])))
    bad = ~r["ok"] | (r["P_fac"] > ns["P_DC_MAX"] + 1e-6)
    return dict(h_viol=int(bad.sum()), viol_kW=kw, viol_pct=pc)


def score(ns, sol, own, tdb, twb, ref=None, cs=None):      # a plan scored by its own model and by the reference
    ref = ref or ns["REF_M"]; cs = ns["C_SCARCE"] if cs is None else cs
    x, g, sp = sol
    f = ns["flows"](x, g, sp, *own, tdb, twb, cs)
    r = ns["flows"](x, g, sp, *ref, tdb, twb, cs)                            # re-pick
    k = ns["flows"](x, g, sp, *ref, tdb, twb, cs, mode=f["tower_app"]) if own[2] > 1 else r   # kept (C1: no choice)
    return f, r, k


# ---------------------------------------------------------------- R1-R2: physics of the corrected chiller model
def physics():
    T = load("--tower-only"); A = load("--tower-only", src=open("archive/before_reference_fix_2026-11-27/cooling_sim.py").read())
    rows = []
    # R1a: full-load COP vs condenser-side temperature; population of EnergyPlus chillers (normalized to COP 6.1)
    txt = open("equipment_curves/Chillers.idf").read()
    objs = [[f.strip() for f in o.split(",")] for o in "\n".join(l.split("!")[0] for l in txt.splitlines()).split(";") if o.strip()]
    cur = {o[1]: o for o in objs if o[0].startswith("Curve:")}
    biq, quad = T["biq"], T["quad"]
    y = np.arange(13, 35.01, .25); pop = []
    for o in objs:
        if o[0] != "Chiller:Electric:EIR" or o[2] == "Autosize": continue
        e, p = [float(v) for v in cur[o[9]][2:12]], [float(v) for v in cur[o[10]][2:7]]
        yy = np.clip(y, e[8], e[9])
        pop.append(6.1 * biq(e, 6.67, 29.44) / biq(e, T["CHWS"], yy))           # full load, CHWS extrapolated
    pop = np.array(pop)
    cop_curve = lambda v, yy: 6.1 * biq(T["CURVES"][v]["eirft"], 6.67, 29.44) / biq(T["CURVES"][v]["eirft"], T["CHWS"], np.clip(yy, 12.78, 35))
    carnot = lambda yy: T["cop"]("tower", 3, 0, 0, yy, 5.)                    # previous C3 (and C2) at full load
    cop_clamp = lambda v, yy: 6.1 * biq(T["CURVES"][v]["eirft"], 6.67, 29.44) / biq(T["CURVES"][v]["eirft"], T["CURVES"][v]["x"][1], np.clip(yy, 12.78, 35))
    pd.DataFrame(dict(T_cd=y, carnot=carnot(y), vsd=cop_curve("vsd", y), vanes=cop_curve("vanes", y), vsd_no_extrap=cop_clamp("vsd", y),
                      pop_p25=np.percentile(pop, 25, 0), pop_p50=np.median(pop, 0), pop_p75=np.percentile(pop, 75, 0),
                      n_pop=len(pop))).to_csv(OUT / "R1_cop_vs_condenser.csv", index=False)
    # R1b: plant COP vs load at 25 C condenser water (staging rule x curve)
    cap = T["CAPS"]["tower"]; L = np.linspace(.03, 1., 400); Q = L * cap
    out = dict(load=L)
    for v, st in [("carnot", "sequential"), ("carnot", "optimal"), ("vsd", "sequential"), ("vsd", "optimal"), ("vanes", "optimal")]:
        with setting(T, CHILLER={"tower": v, "air": "air"}, STAGING=st):
            out[f"{v}_{st}"] = Q / T["chiller"]("tower", Q, T["cop"]("tower", 3, 0, 0, 25., 5.), 3, 25.)
    pd.DataFrame(out).to_csv(OUT / "R1_cop_vs_load.csv", index=False)
    # R1c: air-cooled chiller (dry plant): full-load COP and capacity vs dry-bulb; capacity of the wet chillers
    tdb = np.arange(-5, 46.01, .25); ka = T["CURVES"]["air"]
    pd.DataFrame(dict(T_db=tdb, carnot_air=T["cop"]("air", 3, tdb, tdb),
                      curve_air=2.9 * biq(ka["eirft"], 6.67, 35) / biq(ka["eirft"], T["CHWS"], np.clip(tdb, *ka["y"])),
                      cap_air=T["cap_ratio"]("air", tdb), cap_wet=T["cap_ratio"]("tower", np.clip(tdb, 13, 35)))
                 ).to_csv(OUT / "R1_air_and_capacity.csv", index=False)
    # R2: free cooling on vs off at 60% load (C3, W0, T_db = T_wb + 5), as E1b in tower_results_figs.py
    twb = np.arange(-2, 16.01, .05); TDB = twb + 5
    cases = [("previous reference (Carnot COP, sequential staging)", A, {}),
             ("corrected reference (VSD curve, optimal staging)", T, {}),
             ("constant-speed chiller curve", T, dict(CHILLER={"tower": "vanes", "air": "air"})),
             ("Carnot COP, optimal staging", T, dict(CHILLER={"tower": "carnot", "air": "air"})),
             ("corrected + HX head 35 kPa", T, dict(DP_HX=35.)), ("corrected + HX head 70 kPa", T, dict(DP_HX=70.)),
             ("corrected, false load below min PLR (no cycling)", T, dict(CYCLING=False)),
             ("corrected, no T_chw extrapolation", T, dict(CHWS_CLAMP=True))]
    for lab, M, kw in cases:
        with setting(M, **kw):
            q = .6 * M["CAPS"]["tower"] + 0 * twb
            on, off = M["chain"](q, 1., 3, TDB, twb), M["chain"](q, 1., 3, TDB, twb, hx_on=False)
            w_on = M["evap"](on[1], M["CAP_REJ"], 0, TDB, twb, on[4]["econ"] > 0); w_off = M["evap"](off[1], M["CAP_REJ"], 0, TDB, twb)
            rows.append(pd.DataFrame(dict(case=lab, T_wb=twb, phi=on[4]["f_hx"], comp_saved=1e3 * (off[4]["P_ch_wet"] - on[4]["P_ch_wet"]) / q,
                                          fan_extra=1e3 * (on[4]["P_tower_fan"] - off[4]["P_tower_fan"]) / q,
                                          pump_extra=1e3 * (on[4]["P_cw_pump"] - off[4]["P_cw_pump"]) / q,
                                          net_saved=1e3 * (off[0] - on[0]) / q, water_pct=100 * (w_on / w_off - 1),
                                          dW_m3h=(w_on - w_off) / 1e3, dE_kW=off[0] - on[0],
                                          Qrej_ratio=on[1] / off[1], lam_ratio=(w_on / on[1]) / (w_off / off[1]))))
    pd.concat(rows).to_csv(OUT / "R2_free_cooling.csv", index=False)
    # R2b: operating-regime map of the HX decision, load x wet-bulb (T_db = T_wb + 5), corrected reference, W0
    L, tw = np.linspace(.1, 1., 46), np.arange(-2, 16.01, .1); LL, WW = np.meshgrid(L, tw, indexing="ij")
    q, wb = (LL * T["CAPS"]["tower"]).ravel(), WW.ravel(); db = wb + 5
    on, off = T["chain"](q, 1., 3, db, wb), T["chain"](q, 1., 3, db, wb, hx_on=False)
    w_on = T["evap"](on[1], T["CAP_REJ"], 0, db, wb, on[4]["econ"] > 0); w_off = T["evap"](off[1], T["CAP_REJ"], 0, db, wb)
    pd.DataFrame(dict(load=LL.ravel(), T_wb=wb, phi=on[4]["f_hx"], S_E_kW=off[0] - on[0], dW_m3h=(w_on - w_off) / 1e3,
                      ok_on=on[3], ok_off=off[3])).to_csv(OUT / "R2b_regimes.csv", index=False)
    # R2c: fan / approach decision, chiller mode, 60% load: dW = lambda_bar dQ_rej + Q_bar dlambda (midpoint, exact)
    J = load("--tower-only", "--joint-tower"); rows = []
    for twb_, a in itertools.product((10., 14., 18., 22., 24.), J["APP_OPTS"]):
        qq, wb1 = np.array([.6 * J["CAPS"]["tower"]]), np.array([twb_]); db1 = wb1 + 5
        c = J["chain"](qq, 1., 3, db1, wb1, hx_on=False, app=a); w = J["evap"](c[1], J["CAP_REJ"], 0, db1, wb1, False, a)
        rows.append(dict(T_wb=twb_, approach=a, Q_rej=c[1][0], W_Lh=w[0], lam=w[0] / c[1][0], P_cool=c[0][0],
                         P_comp=c[4]["P_ch_wet"][0], P_fan=c[4]["P_tower_fan"][0], T_cw=c[4]["T_cw"][0], ok=bool(c[3][0])))
    pd.DataFrame(rows).to_csv(OUT / "R2c_fan.csv", index=False)
    print("physics: done")


# ---------------------------------------------------------------- R3: hard daily water budget
MU = np.r_[0, np.geomspace(.25, 3000, 40)]                # $/m3 multiplier grid on the predicted water use
FRACS = (.9, .8, .7, .6)                                   # true budget / reference water without scarcity value


def lagrangian(ns, tdb, twb):
    """Returns plan(c, B): the cheapest plan of model c whose *predicted* water is <= B, found as a Lagrangian
    solution min_d cost(d) + mu*W_hat(d) (41-point mu grid, then 8 bisection steps), with its dual lower bound."""
    cache = {}
    def at(c, mu):
        if (c, mu) not in cache:
            sol = ns["solve"](*c, tdb, twb, cs=mu)
            if sol is None: cache[c, mu] = None
            else:
                f = ns["flows"](*sol, *c, tdb, twb, mu)
                cache[c, mu] = (sol, float((f["cost"] - mu * f["V_cons"]).sum()), float(f["V_cons"].sum()), f["tower_app"])
        return cache[c, mu]
    def plan(c, B):
        ev = [(m, at(c, m)) for m in MU]; ev = [(m, v) for m, v in ev if v is not None]
        feas = [m for m, v in ev if v[2] <= B + 1e-9]
        if not feas: return None
        hi = min(feas); lo = max([m for m, v in ev if m < hi] or [0.])
        for _ in range(8):                                 # bisection between the last infeasible and first feasible mu
            mid = (lo + hi) / 2; v = at(c, mid)
            if v is not None and v[2] <= B + 1e-9: hi = mid
            else: lo = mid
        evs = [(m, v) for (cc, m), v in cache.items() if cc == c and v is not None]
        LB = max(v[1] + m * (v[2] - B) for m, v in evs)   # Lagrangian dual bound (model's own problem)
        return hi, at(c, hi), LB
    return at, plan


def budget_row(ns, tdb, twb, c, B, best, J_ref):           # a model's budget plan scored with the reference (W0)
    if best is None: return dict(planned=False)
    mu, (sol, J, W, app), LB = best
    r = ns["flows"](*sol, *REF, tdb, twb, mu, mode=app)                       # kept: complete decisions
    JR, WR = float((r["cost"] - mu * r["V_cons"]).sum()), float(r["V_cons"].sum())
    return dict(planned=True, mu=mu, W_pred=W, W_ref=WR, overshoot_pct=100 * (WR / B - 1),
                within_budget=WR <= B * (1 + 1e-6), J_pred=J, J_ref=JR, J_ref_opt=J_ref,
                regret_pct=100 * (JR / J_ref - 1), gap_pct=100 * (J - LB) / J, tower_share=float(np.mean(sol[2])),
                **violation(ns, r))


def budget(part):
    days = [t for t in two_plant_days() if part in (None, t[2].lower()[:3])]
    rows = []
    for ns, day, ds in days:
        tdb, twb = ns["use"](day)
        at, plan = lagrangian(ns, tdb, twb)
        W_free = at(REF, 0.)[2]                            # reference water, no scarcity value (tariffs only)
        for frac in FRACS:
            B = frac * W_free; best = {c: plan(c, B) for c in WATER_COMBOS}
            if best[REF] is None: continue
            J_ref = best[REF][1][1]
            for c in WATER_COMBOS:
                rows.append(dict(dataset=ds, day=day, combo=name(c), budget_frac=frac, budget_m3=B, W_free_ref=W_free,
                                 **budget_row(ns, tdb, twb, c, B, best[c], J_ref)))
        print(f"budget: {ds} {day} done", flush=True)
    pd.DataFrame(rows).to_csv(OUT / f"R3_budget_{part or 'all'}.csv", index=False)


# ---------------------------------------------------------------- R8a: water-budget safety margin
WM = (0., .025, .05, .075, .10, .125, .15, .20)          # model plans to (1 - m) x budget; scored against the budget
def wmargin_day(k):                                        # one two-plant day (index 0-9), all budgets and margins
    ns, day, ds = two_plant_days()[k]
    tdb, twb = ns["use"](day); at, plan = lagrangian(ns, tdb, twb); W_free = at(REF, 0.)[2]; rows = []
    for frac in FRACS:
        B = frac * W_free; ref = plan(REF, B)
        if ref is None: continue
        for c, m in itertools.product(WATER_COMBOS[1:], WM):
            rows.append(dict(dataset=ds, day=day, combo=name(c), budget_frac=frac, margin=m, budget_m3=B,
                             **budget_row(ns, tdb, twb, c, B, plan(c, (1 - m) * B), ref[1][1])))
    print(f"wmargin: {ds} {day} done", flush=True)
    return rows


def wmargin():
    from multiprocessing import Pool
    with Pool(10) as p: rows = sum(p.map(wmargin_day, range(10)), [])
    pd.DataFrame(rows).to_csv(OUT / "R8_water_margin.csv", index=False)


# ---------------------------------------------------------------- R8b: power/capacity margin on the 10 two-plant days
EPS2 = (0., .005, .01, .02, .03, .045, .06, .08, .10)
def pmargin():
    rows = []
    for ns, day, ds in two_plant_days():
        tdb, twb = ns["use"](day)
        ref = ns["solve"](*REF, tdb, twb); J_ref = ns["flows"](*ref, *REF, tdb, twb)["cost"].sum()
        for c, eps in itertools.product(MARGIN_COMBOS, EPS2):
            with setting(ns, PLAN_MARGIN=eps): sol = ns["solve"](*c, tdb, twb)
            row = dict(dataset=ds, day=day, combo=name(c), margin=eps, planned=sol is not None)
            if sol is not None:
                f, r, k = score(ns, sol, c, tdb, twb)
                row.update(regret_pct=100 * (r["cost"].sum() / J_ref - 1), **violation(ns, r))
            rows.append(row)
        print(f"pmargin: {ds} {day}", flush=True)
    pd.DataFrame(rows).to_csv(OUT / "R8_power_margin.csv", index=False)


# ---------------------------------------------------------------- R4: planning margin vs failures and regret
EPS = (0., .0025, .005, .01, .02, .03)
def margin(tf):
    ns = load("--real"); rows = []
    for adder, tf_, day in nyc_sweep(ns, (tf,)):
        tdb, twb = ns["use"](day)
        ref = ns["solve"](*REF, tdb, twb); J_ref = ns["flows"](*ref, *REF, tdb, twb)["cost"].sum()
        for c, eps in itertools.product(MARGIN_COMBOS, EPS):
            with setting(ns, PLAN_MARGIN=eps): sol = ns["solve"](*c, tdb, twb)
            row = dict(adder=adder, tower_cap=tf_, day=day, combo=name(c), margin=eps, planned=sol is not None)
            if sol is not None:
                f, r, k = score(ns, sol, c, tdb, twb)
                row.update(regret_pct=100 * (r["cost"].sum() / J_ref - 1), regret_kept_pct=100 * (k["cost"].sum() / J_ref - 1),
                           kept_h_viol=violation(ns, k)["h_viol"], **violation(ns, r))
            rows.append(row)
        print(f"margin: tf {tf_} adder {adder} {day}", flush=True)
    pd.DataFrame(rows).to_csv(OUT / f"R4_margin_tf{tf}.csv", index=False)


# ---------------------------------------------------------------- R5: feasibility phase diagram
LIMITS, CAPM = (2450., 2500., 2550., 2650., 2800., 3000.), (1.1, 1.2, 1.35, 1.5)
def phase():
    rows = []
    for ns, day, ds in two_plant_days():
        for cm, pl in itertools.product(CAPM, LIMITS):
            with setting(ns, CAP_MULT=cm, P_DC_MAX=pl):
                ns["design"](ns["TF"]); tdb, twb = ns["use"](day)
                ref = ns["solve"](*REF, tdb, twb)
                J_ref = ns["flows"](*ref, *REF, tdb, twb)["cost"].sum() if ref else np.nan
                for c in [REF] + MARGIN_COMBOS:
                    sol = ref if c == REF else ns["solve"](*c, tdb, twb)
                    row = dict(dataset=ds, day=day, cap_mult=cm, p_limit=pl, combo=name(c), ref_planned=ref is not None,
                               planned=sol is not None)
                    if sol is not None:
                        f, r, k = score(ns, sol, c, tdb, twb)
                        row.update(regret_pct=100 * (r["cost"].sum() / J_ref - 1) if ref else np.nan, **violation(ns, r))
                    rows.append(row)
            ns["design"](ns["TF"])
        print(f"phase: {ds} {day}", flush=True)
    pd.DataFrame(rows).to_csv(OUT / "R5_phase.csv", index=False)


# ---------------------------------------------------------------- R6: reference uncertainty (one change at a time)
VARIANTS = [("base", {}),
            ("chiller: Carnot COP", dict(CHILLER={"tower": "carnot", "air": "carnot"})),
            ("chiller: constant speed", dict(CHILLER={"tower": "vanes", "air": "air"})),
            ("HX head +50 kPa", dict(DP_HX=50.)),
            ("water: W4 (measured tower)", dict(REF_M=(3, 4, 3))),
            ("GPU power +10%", dict(HOST=1.65)), ("GPU power -10%", dict(HOST=1.35)),
            ("chiller: no T_chw extrapolation", dict(CHWS_CLAMP=True)),
            ("GPU inference +10%", dict(K_GPU={"inf": 1.1, "train": 1., "idle": 1.})),
            ("GPU training (active) +10%", dict(K_GPU={"inf": 1., "train": 1.1, "idle": 1.})),
            ("GPU idle +10%", dict(K_GPU={"inf": 1., "train": 1., "idle": 1.1})),
            ("GPU host overhead +10%", dict(HOST=1.55))]
def refvar():
    rows = []
    for ns, day, ds in two_plant_days():
        tdb, twb = ns["use"](day)
        plans = {c: ns["solve"](*c, tdb, twb) for c in ns["COMBOS"]}          # each model's plan: base assumptions
        for vname, kw in VARIANTS:
            with setting(ns, **kw):
                R = ns["REF_M"]; ref = ns["solve"](*R, tdb, twb)
                J_ref = ns["flows"](*ref, *R, tdb, twb)["cost"].sum() if ref else np.nan
                for c, sol in plans.items():
                    row = dict(dataset=ds, day=day, variant=vname, combo=name(c), planned=sol is not None, ref_planned=ref is not None)
                    if sol is not None:
                        f, r, k = score(ns, sol, c, tdb, twb, ref=R)
                        q = ns["flows"](*sol, *R, tdb, twb, mode=f["app_req"]) if c[2] > 1 else r   # requested HX/approach
                        row.update(regret_pct=100 * (r["cost"].sum() / J_ref - 1), regret_kept_pct=100 * (k["cost"].sum() / J_ref - 1),
                                   regret_req_pct=100 * (q["cost"].sum() / J_ref - 1), req_h_viol=violation(ns, q)["h_viol"],
                                   h_req_ne_run=int((f["app_req"] != f["tower_app"]).sum()),
                                   kept_h_viol=violation(ns, k)["h_viol"], E_ref=r["P_fac"].sum() / 1e3, V_ref=r["V_cons"].sum(),
                                   **violation(ns, r))
                    rows.append(row)
        print(f"refvar: {ds} {day}", flush=True)
    pd.DataFrame(rows).to_csv(OUT / "R6_refvar.csv", index=False)


# ---------------------------------------------------------------- R6b: combined reference uncertainty (full factorial)
FACTORS = dict(chiller=[("variable speed", {}), ("constant speed", dict(CHILLER={"tower": "vanes", "air": "air"}))],
               hx_head=[("0 kPa", {}), ("50 kPa", dict(DP_HX=50.))],
               water=[("W0", {}), ("W4", dict(REF_M=(3, 4, 3)))],
               gpu=[("-5%", dict(HOST=1.425)), ("0", {}), ("+5%", dict(HOST=1.575))])
def refcomb_part(part):
    rows = []
    for ns, day, ds in [t for t in two_plant_days() if t[2].lower()[:3] == part]:
        tdb, twb = ns["use"](day)
        plans = {c: ns["solve"](*c, tdb, twb) for c in ns["COMBOS"]}          # plans made once, base assumptions
        for levels in itertools.product(*FACTORS.values()):
            kw = {k: v for _, d in levels for k, v in d.items()}
            with setting(ns, **kw):
                R = ns["REF_M"]; ref = ns["solve"](*R, tdb, twb)
                J_ref = ns["flows"](*ref, *R, tdb, twb)["cost"].sum() if ref else np.nan
                for c, sol in plans.items():
                    row = dict(dataset=ds, day=day, **{f: l for f, (l, _) in zip(FACTORS, levels)}, combo=name(c),
                               planned=sol is not None, ref_planned=ref is not None)
                    if sol is not None:
                        f, r, k = score(ns, sol, c, tdb, twb, ref=R)
                        row.update(regret_pct=100 * (r["cost"].sum() / J_ref - 1), **violation(ns, r))
                    rows.append(row)
        print(f"refcomb: {ds} {day}", flush=True)
    return rows


def refcomb():
    from multiprocessing import Pool
    with Pool(2) as p: rows = sum(p.map(refcomb_part, ["syn", "nyc"]), [])
    pd.DataFrame(rows).to_csv(OUT / "R6b_refcomb.csv", index=False)


# ---------------------------------------------------------------- R9: Braun lookup table vs the direct Braun solver
def tablecheck():
    """Interpolation error of the C3 tower table (trilinear in load, T_db, T_wb) against refine_water_validation's
    direct Braun e-NTU solution at the same inputs: random points over the table domain, points near its
    breakpoints (min flow, 18 C floor, 32 C limit, full fan) and every reference operating hour (two-plant runs).
    Iteration convergence (conv_T) is a different error and is checked in cooling_sim.py."""
    import refine_water_validation as rw
    T = load(); cal = rw.calibrate(1.25); rng = np.random.default_rng(0); pts = []
    for _ in range(1500):                                   # random, chiller (18 C floor) and economizer (10.5 C) tables
        db = rng.uniform(-4, 46); wb = rng.uniform(-6, min(db - .1, 32)); pts.append(("random", rng.uniform(.05, 1), db, wb, rng.random() < .3))
    for l in (.28, .3, .32):                                # minimum condenser flow (F_MIN = 0.3)
        for wb in np.arange(4, 28, 2.): pts.append(("near min flow", l, wb + 6, wb, False))
    for wb in np.arange(13., 15.01, .25):                   # setpoint T_wb + 4 reaches the 18 C floor
        for l in (.3, .6, .9): pts.append(("near 18 C floor", l, wb + 5, wb, False))
    for wb in np.arange(26., 30.01, .5):                    # leaving water near the 32 C limit, fan near full speed
        for l in (.6, .8, 1.): pts.append(("near 32 C / full fan", l, wb + 8, wb, False))
    H = pd.read_csv("Sim_figs/cooling_sim_hourly.csv"); H = H[(H.combo == "P3-W0-C3") & (H.Q_rej > 0)]
    for (day, hr), g in H.groupby(["day", "hour"]):
        tdb, twb = T["use"](day) if day in T["DAYS"] else (None, None)
        if tdb is None: continue
        r = g.iloc[0]; pts.append(("reference operating hours", min(max(r.Q_rej / T["CAP_REJ"], .05), 1), tdb[hr], twb[hr], r.tower_app > 0))
    rows = []
    for kind, l, db, wb, econ in pts:
        wb = min(wb, db - .1); Q = np.array([l * T["CAP_REJ"]])
        e_t, f_t, tw_t = (float(v[0]) for v in T["braun_op"](Q, T["CAP_REJ"], np.array([db]), np.array([wb]), econ=np.array([econ])))
        floor = T["CHWS"] - T["HX"] if econ else T["TW_MIN"]
        e_d, f_d, tw_d = rw.braun_hour(l * rw.CAP, db, wb, 1.25, "setpoint", cal, setpoint=max(wb + 4., floor),
                                       flow_frac=max(T["F_MIN"], l), full=True)
        e_d = e_d / (l * rw.CAP) * Q[0]
        p_t = T["chiller"]("tower", np.array([.85 * Q[0]]), None, 3, max(tw_t, T["TW_MIN"]))[0]   # chiller kW at each tw
        p_d = T["chiller"]("tower", np.array([.85 * Q[0]]), None, 3, max(tw_d, T["TW_MIN"]))[0]
        rows.append(dict(kind=kind, load=l, T_db=db, T_wb=wb, econ=econ, tw_table=tw_t, tw_direct=tw_d, dtw_K=tw_t - tw_d,
                         evap_err_pct=100 * (e_t / e_d - 1) if e_d > 0 else np.nan, fan_table=f_t, fan_direct=f_d,
                         fan_kW_err=T["FAN"] * T["CAP_REJ"] * (f_t**3 - f_d**3), chiller_kW_err=p_t - p_d,
                         chiller_err_pct=100 * (p_t / p_d - 1) if p_d > 0 else np.nan))
    pd.DataFrame(rows).to_csv(OUT / "R9_table_check.csv", index=False); print("tablecheck: done")


# ---------------------------------------------------------------- R10: diagnosis (headroom, P2 parts, objective error, legacy C3)
LEGACY = [("C3-legacy: Carnot COP, sequential staging", dict(CHILLER={"tower": "carnot", "air": "carnot"}, STAGING="sequential", CYCLING=False)),
          ("legacy + least-power staging", dict(CHILLER={"tower": "carnot", "air": "carnot"}, CYCLING=False)),
          ("legacy + manufacturer curves", dict(STAGING="sequential", CYCLING=False)),
          ("C3-corrected (reference)", {})]
DIAG = [(1, 0, 3), (2, 0, 3), (3, 0, 1), (3, 0, 2), (3, 0, 3)]


def slack_rows(ns, f, r, tag):                             # hourly predicted slack H and its error eps = H - true slack
    G = ns["P_DC_MAX"]; out = []
    lims = dict(P_fac=(f["P_fac"], G, r["P_fac"], G, G), Q_dry=(f["Q_dry"], ns["CAPS"]["air"], r["Q_dry"], ns["CAPS"]["air"], ns["CAPS"]["air"]),
                Q_wet=(f["Q_wet"], ns["CAPS"]["tower"], r["Q_wet"], ns["CAPS"]["tower"], ns["CAPS"]["tower"]),
                Q_rej=(f["Q_rej"], ns["CAP_REJ"], r["Q_rej"], ns["CAP_REJ"], ns["CAP_REJ"]),
                ch_dry=(f["Qc_dry"], f["cap_ch_dry"], r["Qc_dry"], r["cap_ch_dry"], ns["CAPS"]["air"]),
                ch_wet=(f["Qc_wet"], f["cap_ch_wet"], r["Qc_wet"], r["cap_ch_wet"], ns["CAPS"]["tower"]))
    for k, (gh, Gh, g, Gr, nom) in lims.items():
        if nom <= 0: continue
        H = 100 * (np.asarray(Gh) - gh) / nom; S = 100 * (np.asarray(Gr) - g) / nom
        out.append(pd.DataFrame(dict(constraint=k, hour=np.arange(len(H)), H_pct=H, eps_pct=H - S, violated=S < -1e-6, **tag)))
    return out


def diagnose():
    hs, p2, ob, lg = [], [], [], []
    for ns, day, ds in two_plant_days():
        tdb, twb = ns["use"](day)
        ref = ns["solve"](*REF, tdb, twb); fr = ns["flows"](*ref, *REF, tdb, twb); J_ref = fr["cost"].sum()
        for c in DIAG:                                     # (1) slack and its error, hourly, every limit
            sol = ns["solve"](*c, tdb, twb)
            if sol is None: continue
            f, r, k = score(ns, sol, c, tdb, twb)
            hs += slack_rows(ns, f, r, dict(dataset=ds, day=day, model=name(c)))
            if c == (2, 0, 3):                             # (2) P2's IT error by hardware, in its own plan
                x, g, sp = sol; d2, d3 = ns["pools"](x, g, 2), ns["pools"](x, g, 3)
                part = lambda d, ks: sum(d[q] for q in ks) * (1 + ns["NET"])
                inf_, tr_ = list(ns["GPU_INF"]), list(ns["GPU_TR"])
                p2.append(pd.DataFrame(dict(dataset=ds, day=day, hour=np.arange(len(x)), x=x, train=g, s=sp,
                    dCPU=part(d2, ns["CPU"]) - part(d3, ns["CPU"]), dGPU_inf=part(d2, inf_) - part(d3, inf_),
                    dGPU_train=part(d2, tr_) - part(d3, tr_), dQ_plant=f["Q_plant"] - r["Q_plant"],
                    dQ_dry=f["Q_dry"] - r["Q_dry"], H_dry=ns["CAPS"]["air"] - f["Q_dry"],
                    viol_dry=r["Q_dry"] > ns["CAPS"]["air"] + 1e-6, P_fac_ref=r["P_fac"], P_fac_pred=f["P_fac"])))
        plans = {c: ns["solve"](*c, tdb, twb) for c in ns["COMBOS"]}
        for c, sol in plans.items():                       # (3) objective error of W1-W4 across the 39 plans, fixed decisions
            if sol is None: continue
            f0 = ns["flows"](*sol, *c, tdb, twb); m = f0["app_req"]
            base = ns["flows"](*sol, *REF, tdb, twb, mode=m)["cost"].sum()
            for j in (1, 2, 3, 4):
                ob.append(dict(dataset=ds, day=day, plan=name(c), water=f"W{j}", J_ref=J_ref,
                               delta=ns["flows"](*sol, 3, j, 3, tdb, twb, mode=m)["cost"].sum() - base))
        for lab, kw in LEGACY:                             # (4) legacy-reference ablation, as planning models
            with setting(ns, **kw):
                sol = ns["solve"](*REF, tdb, twb); f = ns["flows"](*sol, *REF, tdb, twb) if sol else None
            row = dict(dataset=ds, day=day, config=lab, planned=sol is not None)
            if sol is not None:
                r = ns["flows"](*sol, *REF, tdb, twb); k = ns["flows"](*sol, *REF, tdb, twb, mode=f["tower_app"])
                row.update(E_pred=f["P_fac"].sum() / 1e3, E_ref=r["P_fac"].sum() / 1e3, V_pred=f["V_cons"].sum(),
                           V_ref=r["V_cons"].sum(), regret_pct=100 * (r["cost"].sum() / J_ref - 1),
                           regret_kept_pct=100 * (k["cost"].sum() / J_ref - 1), h_hx=int((f["tower_app"] > 0).sum()),
                           h_hx_ref=int((fr["tower_app"] > 0).sum()), E_ref_opt=fr["P_fac"].sum() / 1e3,
                           V_ref_opt=fr["V_cons"].sum(), tower_share=float(np.mean(sol[2])), **violation(ns, r))
            lg.append(row)
        print(f"diagnose: {ds} {day}", flush=True)
    pd.concat(hs).to_csv(OUT / "R10_slack.csv", index=False); pd.concat(p2).to_csv(OUT / "R10_p2_parts.csv", index=False)
    pd.DataFrame(ob).to_csv(OUT / "R10_objective_error.csv", index=False); pd.DataFrame(lg).to_csv(OUT / "R10_legacy.csv", index=False)


# ---------------------------------------------------------------- R8c: targeted margins (one limit) vs uniform
# single limits, then each model's breaking set from R10. C1/C2 have no chiller-capacity limit (a "ch" margin is
# a no-op for them), so their chiller breaches can only be covered through the plant-heat limits Q_wet + Q_dry.
TARGETS = [((2, 0, 3), "Q_dry"), ((2, 0, 3), "P_fac"), ((3, 0, 2), "P_fac"), ((3, 0, 2), "Q_dry"),
           ((3, 0, 1), "Q_dry"), ((3, 0, 1), "P_fac"),
           ((2, 0, 3), "P_fac+Q_dry+ch"), ((3, 0, 1), "Q_wet+Q_dry"), ((3, 0, 2), "P_fac+Q_wet+Q_dry")]
def tmargin():
    rows = []
    for ns, day, ds in two_plant_days():
        tdb, twb = ns["use"](day)
        ref = ns["solve"](*REF, tdb, twb); J_ref = ns["flows"](*ref, *REF, tdb, twb)["cost"].sum()
        for (c, k), eps in itertools.product(TARGETS, EPS2):
            with setting(ns, PLAN_MARGIN={q: eps for q in k.split("+")}): sol = ns["solve"](*c, tdb, twb)
            row = dict(dataset=ds, day=day, combo=name(c), target=k, margin=eps, planned=sol is not None)
            if sol is not None:
                f, r, kk = score(ns, sol, c, tdb, twb)
                row.update(regret_pct=100 * (r["cost"].sum() / J_ref - 1), **violation(ns, r))
            rows.append(row)
        print(f"tmargin: {ds} {day}", flush=True)
    pd.DataFrame(rows).to_csv(OUT / "R8c_targeted_margin.csv", index=False)


# ---------------------------------------------------------------- R7: wet/dry split resolution
def grid(step):
    ns = load("--real"); rows = []
    S = np.round(np.arange(0, 1 + 1e-9, step), 4); ns["SPLIT"], ns["sg"] = S, S[None, None, None, :]
    for adder, tf, day in nyc_sweep(ns):
        tdb, twb = ns["use"](day)
        ref = ns["solve"](*REF, tdb, twb); J_ref = ns["flows"](*ref, *REF, tdb, twb)["cost"].sum()
        for c in [(1, 0, 3), (2, 0, 3)]:
            sol = ns["solve"](*c, tdb, twb); row = dict(step=step, adder=adder, tower_cap=tf, day=day, combo=name(c),
                                                        planned=sol is not None, J_ref_opt=J_ref)
            if sol is not None:
                f, r, k = score(ns, sol, c, tdb, twb); row.update(regret_pct=100 * (r["cost"].sum() / J_ref - 1), **violation(ns, r))
            rows.append(row)
        print(f"grid {step}: {adder} {tf} {day}", flush=True)
    pd.DataFrame(rows).to_csv(OUT / f"R7_grid_{step}.csv", index=False)


if __name__ == "__main__":
    cmd, arg = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else None)
    if cmd == "physics": physics()
    elif cmd == "budget": budget(arg)
    elif cmd == "margin": margin(float(arg))
    elif cmd == "phase": phase()
    elif cmd == "refvar": refvar()
    elif cmd == "grid": grid(float(arg))
    elif cmd == "wmargin": wmargin()
    elif cmd == "pmargin": pmargin()
    elif cmd == "refcomb": refcomb()
    elif cmd == "tablecheck": tablecheck()
    elif cmd == "diagnose": diagnose()
    elif cmd == "tmargin": tmargin()
    elif cmd == "figs":
        import robustness_figs; robustness_figs.main()
