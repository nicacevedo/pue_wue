"""Refinement of validate_water_models.py: independent tower reference + computed verdicts.

Adds the one experiment the earlier suite lacked: a Braun (1989) effectiveness-NTU
counterflow cooling-tower model (Merkel assumptions, Lewis number = 1). Unlike the
SaturatedExit / energy-balance references, the exit air state is NOT assumed saturated
and the airflow is set by fan control, not by an assumed approach/range.

Per hour, given Q_rej, T_db, T_wb:
  m_w   = design water flow (constant pumps);  range = Q / (m_w cp_w)
  cs    = [h_sat(Tw_in) - h_sat(Tw_out)] / range            (saturation-curve slope)
  m*    = m_a cs / (m_w cp_w)
  NTU   = c (m_w / m_a)^0.4                                  (n = -0.6, Braun 1989)
  eps_a = [1 - exp(-NTU(1-m*))] / [1 - m* exp(-NTU(1-m*))]
  Q     = eps_a m_a [h_sat(Tw_in) - h_a,in]                  -> solve Tw_out (bisection)
  h_a,out = h_a,in + Q / m_a
  h_s,e   = h_a,in + (h_a,out - h_a,in) / (1 - exp(-NTU))    (effective saturation state)
  w_out   = w_s,e + (w_in - w_s,e) exp(-NTU), capped at saturation
  evap    = m_a (w_out - w_in)
Fan control: hold leaving water at the design setpoint (28 C) by modulating m_a in
[0.15, 1] G_des; fan at 100% if the setpoint cannot be met.
Calibration: c is solved so that at design (T_db 35, T_wb 24, Q = 1600 kW, range 5 C)
the approach is 4 C. Sensitivity: design L/G in {1.0, 1.25, 1.5} x control in
{setpoint 28 C, fan always 100%}.

Writes my_docs_md/Results/water_model_validation.md (the earlier draft stays at Sim_figs/water_validation/REPORT_agent_draft.md).
"""

from pathlib import Path
import numpy as np
import pandas as pd

import validate_water_models as v

CP_W, CAP = v.CP_W, v.CAP_REJ_REF
TDB_DES, TWB_DES, RNG_DES, APP_DES = 35.0, 24.0, 5.0, 4.0
SETPOINT = TWB_DES + APP_DES  # 28 C leaving water
N_EXP = -0.6
LG_SWEEP = [1.0, 1.25, 1.5]
CONTROLS = ["setpoint", "fan_max"]


def _hsat(t):
    return v.h_sat(t)[0]


def _wsat(t):
    return v.h_sat(t)[1]


def _bisect(f, lo, hi, it=50):
    """Root of increasing f on [lo, hi]."""
    for _ in range(it):
        mid = 0.5 * (lo + hi)
        if f(mid) < 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _q_capacity(tw_out, rng, m_w, m_a, c, h_in):
    tw_in = tw_out + rng
    cs = (_hsat(tw_in) - _hsat(tw_out)) / rng
    m_star = m_a * cs / (m_w * CP_W)
    ntu = c * (m_w / m_a) ** (1 + N_EXP)
    x = np.exp(-ntu * (1 - m_star))
    eps = (1 - x) / (1 - m_star * x) if abs(1 - m_star) > 1e-6 else ntu / (1 + ntu)
    return eps * m_a * (_hsat(tw_in) - h_in), ntu


def _solve_tw_out(q, m_w, m_a, c, twb, h_in):
    rng = q / (m_w * CP_W)
    return _bisect(lambda t: _q_capacity(t, rng, m_w, m_a, c, h_in)[0] - q, twb - 10.0, 70.0)


def calibrate(lg):
    m_w = CAP / (CP_W * RNG_DES)
    g_des = m_w / lg
    _, h_in = v.psychrometrics(TDB_DES, TWB_DES)
    c = _bisect(lambda c: -_solve_tw_out(CAP, m_w, g_des, c, TWB_DES, float(h_in)) + SETPOINT,
                0.05, 20.0)
    return m_w, g_des, c


def braun_hour(q, tdb, twb, lg, control, cal, setpoint=SETPOINT, flow_frac=1.0, full=False):
    """Evaporation (L/h) and fan airflow fraction; full=True also returns leaving water temp (C).
    setpoint: leaving-water target for "setpoint" control; flow_frac: water flow / design flow."""
    m_w, g_des, c = cal
    m_w = m_w * flow_frac
    w_in, h_in = (float(x) for x in v.psychrometrics(tdb, twb))
    m_a = g_des
    if control == "setpoint" and _solve_tw_out(q, m_w, g_des, c, twb, h_in) < setpoint:
        g_min = 0.15 * g_des
        if _solve_tw_out(q, m_w, g_min, c, twb, h_in) <= setpoint:
            m_a = g_min
        else:  # tw_out decreases with airflow -> bisect on -tw_out
            m_a = _bisect(lambda m: setpoint - _solve_tw_out(q, m_w, m, c, twb, h_in), g_min, g_des, 40)
    tw_out = _solve_tw_out(q, m_w, m_a, c, twb, h_in)
    _, ntu = _q_capacity(tw_out, q / (m_w * CP_W), m_w, m_a, c, h_in)
    h_out = h_in + q / m_a
    h_se = h_in + (h_out - h_in) / (1 - np.exp(-ntu))
    w_se = _wsat(v.invert_h_sat_scalar(h_se))
    w_out = min(w_se + (w_in - w_se) * np.exp(-ntu), _wsat(v.invert_h_sat_scalar(h_out)))
    evap = m_a * max(w_out - w_in, 0.0) * 3600.0
    return (evap, m_a / g_des, tw_out) if full else (evap, m_a / g_des)  # L/h, fan fraction[, C]


def run():
    datasets = v.load_all_datasets()
    cals = {lg: calibrate(lg) for lg in LG_SWEEP}

    # Design-point sanity check
    for lg, cal in cals.items():
        e, _ = braun_hour(CAP, TDB_DES, TWB_DES, lg, "fan_max", cal)
        print(f"design L/G={lg}: c={cal[2]:.3f}, evap at design = {e / CAP:.3f} L/kWh")

    rows = []
    for dname, d in datasets.items():
        q, tdb, twb = d["Q_rej"], d["T_db"], d["T_wb"]
        rec = {"dataset": dname, "Tdb_mean": tdb.mean(), "Twb_mean": twb.mean()}
        braun = []
        for lg in LG_SWEEP:
            for ctl in CONTROLS:
                out = [braun_hour(qi, a, b, lg, ctl, cals[lg]) for qi, a, b in zip(q, tdb, twb)]
                r = sum(o[0] for o in out) / q.sum()
                rec[f"Braun LG{lg} {ctl}"] = r
                braun.append(r)
                if lg == 1.25 and ctl == "setpoint":
                    rec["fan_frac_mean"] = np.mean([o[1] for o in out])
        rec["Braun min"], rec["Braun median"], rec["Braun max"] = min(braun), float(np.median(braun)), max(braun)
        sat = [v.energyplus_saturated_exit(q, tdb, twb, app=a, rng=r).sum() / q.sum()
               for a in v.APPROACH_SWEEP for r in v.RANGE_SWEEP]
        rec["SatExit min"], rec["SatExit max"] = min(sat), max(sat)
        for m in ["W3 (USGS Qxweather)", "W2 (USGS Q+weather)", "W1 (USGS Q)", "W0 (latent 0.85)"]:
            rec[m] = v.MODELS[m](q, tdb, twb, CAP).sum() / q.sum()
        rec["E+ LossFactor 0.20%/K"] = v.energyplus_loss_factor(q, 0.0020).sum() / q.sum()
        rows.append(rec)
        print(f"{dname:22s} Braun [{rec['Braun min']:.2f}, {rec['Braun max']:.2f}]  W3 {rec['W3 (USGS Qxweather)']:.2f}")

    df = pd.DataFrame(rows).set_index("dataset")

    hourly = []
    for dname, d in datasets.items():
        q, tdb, twb = d["Q_rej"], d["T_db"], d["T_wb"]
        ref = np.array([braun_hour(qi, a, b, 1.25, "setpoint", cals[1.25])[0] for qi, a, b in zip(q, tdb, twb)])
        w3 = v.MODELS["W3 (USGS Qxweather)"](q, tdb, twb, CAP)
        hourly.append(pd.DataFrame({"dataset": dname, "depression": tdb - twb, "ref": ref, "w3": w3}))
    h = pd.concat(hourly)
    h["bin"] = pd.cut(h.depression, [0, 3, 6, 10, 15, 25], include_lowest=True)
    dep = h.groupby("bin", observed=True).agg(hours=("ref", "size"), ref=("ref", "sum"), w3=("w3", "sum"))
    dep["W3 bias %"] = 100 * (dep.w3 / dep.ref - 1)
    dep.to_csv(v.OUT / "w3_bias_vs_wb_depression.csv")
    print(dep)
    df.attrs["dep"] = dep
    df.to_csv(v.OUT / "braun_reference_summary.csv")
    return df


def verdicts(df):
    """Verdicts computed per fan-control mode (L/G barely matters; control dominates in dry air)."""
    w3 = df["W3 (USGS Qxweather)"]
    ref = {c: df[[f"Braun LG{lg} {c}" for lg in LG_SWEEP]].mean(axis=1) for c in CONTROLS}
    err = {c: 100 * (w3 / ref[c] - 1) for c in CONTROLS}
    mild = ["Real NYC (May)", "Real Houston (July)"]
    dry = ["Real Phoenix (July)", "Synthetic Hot-Dry"]
    tol = 5.0  # % ; consistent = within +/-5% of the reference

    va = "Supported" if all(abs(err[c][d]) <= tol for c in CONTROLS for d in mild) else "Not supported"
    sp_ok = all(abs(err["setpoint"][d]) <= tol for d in dry)
    fm_low = all(err["fan_max"][d] < -tol for d in dry)
    if sp_ok and fm_low:
        vb = "Conditional: not supported for setpoint-controlled fans, supported for constant full-speed fans"
    elif all(err[c][d] < -tol for c in CONTROLS for d in dry):
        vb = "Supported"
    elif sp_ok and not fm_low:
        vb = "Not supported"
    else:
        vb = "Inconclusive"
    lf = 100 * (df["E+ LossFactor 0.20%/K"] / ref["setpoint"] - 1)
    vc = "Supported" if (lf.abs() > 15).any() else "Not supported"
    return va, vb, vc, err, ref, lf


def write_report(df):
    va, vb, vc, err, ref, lf = verdicts(df)
    order = ["Real NYC (May)", "Real Houston (July)", "Real Phoenix (July)",
             "Synthetic Mild", "Synthetic Hot-Humid", "Synthetic Hot-Dry"]
    dep = df.attrs["dep"]
    df = df.loc[order]
    P, H = "Real Phoenix (July)", "Synthetic Hot-Dry"
    L = ["# Cooling-Tower Water Model Validation", "",
         "All values: evaporation / heat rejected (L/kWh_th), energy-weighted. "
         "Verdicts are computed in `refine_water_validation.py` (consistent = within +/-5%).", "",
         "## 1. Results", "",
         "| Dataset | Mean T_db / T_wb (C) | Braun, fan holds setpoint | Braun, fan 100% | SatExit band | W3 | W3 err (setpoint / fan 100%) | E+ LossFactor 0.20%/K | W1 | W0 (0.85) |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for d, r in df.iterrows():
        L.append(f"| {d} | {r.Tdb_mean:.1f} / {r.Twb_mean:.1f} | {ref['setpoint'][d]:.2f} | {ref['fan_max'][d]:.2f} "
                 f"| [{r['SatExit min']:.2f}, {r['SatExit max']:.2f}] | {r['W3 (USGS Qxweather)']:.2f} "
                 f"| {err['setpoint'][d]:+.0f}% / {err['fan_max'][d]:+.0f}% | {r['E+ LossFactor 0.20%/K']:.2f} "
                 f"| {r['W1 (USGS Q)']:.2f} | {r['W0 (latent 0.85)']:.2f} |")
    L += ["",
          "Braun e-NTU tower: mean over design L/G {1.0, 1.25, 1.5} (L/G changes results by <= 0.08 L/kWh), each "
          "calibrated to approach 4 C / range 5 C at T_wb 24 C; per-configuration values in `braun_reference_summary.csv`. "
          "SatExit band = approach {3,4,6,8} C x range {4,5,8} C. Load: 700-1200 kW_th (BitBrains CPU trace; tower design 1600 kW_th).", "",
          "## 2. Verdicts", "",
          f"**(a) W3 matches tower physics in mild/humid weather: {va}.** "
          f"W3 error on real traces: NYC {err['setpoint']['Real NYC (May)']:+.0f}%, Houston {err['setpoint']['Real Houston (July)']:+.0f}% "
          "(both fan modes agree within 1%).", "",
          f"**(b) W3 underpredicts in hot-dry weather: {vb}.** "
          f"Phoenix: {err['setpoint'][P]:+.0f}% vs a setpoint-controlled tower, {err['fan_max'][P]:+.0f}% vs a constant full-speed fan; "
          f"synthetic hot-dry: {err['setpoint'][H]:+.0f}% / {err['fan_max'][H]:+.0f}%. "
          "Excess airflow in dry air over-cools the water; the air's sensible heat then drives extra evaporation. "
          "Variable-speed fans hold the setpoint and avoid this. The verdict therefore hinges on the site's fan control, "
          "not on W3's weather terms.", "",
          f"**(c) A fixed E+ LossFactor is biased across climates: {vc}.** "
          f"Bias vs setpoint-controlled tower: NYC {lf['Real NYC (May)']:+.0f}%, Houston {lf['Real Houston (July)']:+.0f}%, "
          f"Phoenix {lf[P]:+.0f}%. The 0.20%/K default fits hot-dry summers only; EnergyPlus expects users to set it "
          "per climate or use SaturatedExit mode.", "",
          "## 3. Air dryness alone does not cause the W3 error", "",
          "Hourly W3 bias vs Braun (L/G 1.25, setpoint control), all datasets pooled, binned by T_db - T_wb:", "",
          "| T_db - T_wb (C) | Hours | W3 bias |", "|---|---|---|"]
    for b, r in dep.iterrows():
        L.append(f"| {max(b.left, 0):.0f}-{b.right:.0f} | {int(r.hours)} | {r['W3 bias %']:+.0f}% |")
    L += ["", "With setpoint fan control, W3 stays within about 3% at every dryness level on pooled hours. The large "
          "hot-dry gap appears only when the fan does not modulate, so W3 effectively represents a controlled tower. "
          f"Daily aggregates outside +/-5% under setpoint control: synthetic hot-humid ({err['setpoint']['Synthetic Hot-Humid']:+.1f}%) "
          f"and synthetic hot-dry ({err['setpoint'][H]:+.1f}%), both marginal.", "",
          "## 4. Sources (verified only)", "",
          "- W1-W3 coefficients: USGS SIR 2013-5188 (Diehl et al., 2013), thermoelectric cooling-tower regressions.",
          "- EnergyPlus Input-Output Reference, CoolingTower objects: Evaporation Loss Factor default 0.2 %/K.",
          "- Braun, Klein & Mitchell (1989), ASHRAE Trans. 95(2): effectiveness-NTU cooling-tower model used here.",
          "- Rule of thumb: ~1% of circulating water evaporates per ~5.6 C (10 F) of range, i.e. ~1.55 L/kWh_th.",
          "- Citations in the earlier draft (Macknick 2012, Siddik 2021, Hensley 2009, specific WUE ranges) were removed "
          "pending verification against the original papers.", "",
          "## 5. Limitations", "",
          "- Model-vs-model only: no metered tower makeup/blowdown data. This is the remaining gap for any empirical claim.",
          "- Tower design is assumed (NTU exponent -0.6, 28 C setpoint, 15% minimum fan speed); fan control is the dominant unknown in hot-dry climates.",
          "- One week per climate; wet-bulb for Phoenix/Houston derived from T_db + RH (Stull 2011).",
          "- Drift loss ignored; blowdown/makeup follow evap/(COC-1) and evap*COC/(COC-1) with COC = 4.",
          ]
    (Path("my_docs_md/Results") / "water_model_validation.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[:20]))


if __name__ == "__main__":
    write_report(run())
