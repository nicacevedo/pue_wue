"""Tower-only mode tests for cooling_sim.py: chiller, partial and full economizer (water-side HX).
C2 is checked against the closed form of 'my_docs_md/Chiller to Flow to Heat to Power.md' (sections 2-3); C3 (Braun tower,
staging) is checked for balance, convergence and range only. Run: python test_tower_modes.py"""
import sys
import numpy as np

sys.argv = ["cooling_sim.py", "--tower-only"]              # cooling_sim runs at import: load its model part only
src = open("cooling_sim.py").read()
ns = {"__name__": "cooling_sim"}
exec(src[:src.index("# Simulate and store results")], ns)
chain, evap, CAPS, CAP_REJ, gain_inputs = ns["chain"], ns["evap"], ns["CAPS"], ns["CAP_REJ"], None
DT, APP, HX, CHWS, RNG, F_MIN = (ns[k] for k in ("DT", "APP", "HX", "CHWS", "RNG", "F_MIN"))
ETA_H, ETA_M, RCP, DP_CW = ns["ETA_H"], ns["ETA_M"], ns["RCP"], ns["DP_CW"]
assert CAPS["air"] == 0 and list(ns["SPLIT"]) == [1.]

Q = 0.6 * CAPS["tower"]                                    # kW cooling load (above minimum flow, asserted below)
k = (4.7 + 273.15) / (6.1 * (CHWS - 2 + 273.15) * (37 - 4.7))
beta = 1 / (1 - DP_CW / (ETA_H * RCP * RNG))
def doc(twb):                                              # closed form, sections 2-3 (dt = design 6 K)
    f = np.clip((CHWS + DT - (twb + APP + HX)) / DT, 0, 1)
    P = (1 - f) * Q * k * (np.maximum(twb + 11, 25) - (CHWS - 2))
    return f, P, beta * (Q + P)

fails = []
def check(name, ok):
    print(f"  [{'ok' if ok else 'FAIL'}] {name}"); ok or fails.append(name)

T = np.array([5, 6.4, 6.6, 7.5, 10, 12.4, 12.6, 13.9, 14.1, 20, 26.])   # wet-bulb, either side of each breakpoint
TDB = T + 5
print(f"Tower-only, Q_load = {Q:.0f} kW, beta = {beta:.5f}")

print("\nC2 vs closed form:")
Pc, Qr, Vcw, ok, d = chain(Q + 0 * T, 1., 2, TDB, T)
f, P, R = doc(T)
check("flow above minimum (closed form valid)", bool(np.all(Vcw > F_MIN * ns["V_CW_DES"] * 1.001)))
check("HX share f", np.allclose(d["f_hx"], f, rtol=0, atol=1e-12))
check("compressor power", np.allclose(d["P_ch_wet"], P, rtol=1e-9))
check("tower heat Q_rej = beta (Q + P)", np.allclose(Qr, R, rtol=1e-6))
Tg = np.arange(0, 30, .01); _, _, _, _, dg = chain(Q + 0 * Tg, 1., 2, Tg + 5, Tg)
dP = np.diff(dg["P_ch_wet"])
check("compressor power nondecreasing in T_wb", bool(np.all(dP >= -1e-9)))
check(f"continuous (max step {dP.max():.3f} kW per 0.01 K <= 0.0125 Q x 0.01 K)", bool(dP.max() <= .0125 * Q * .01 * 1.001))
print("  T_wb  f      P_comp kW  Q_rej kW")
for t, a, b, c in zip(T, d["f_hx"], d["P_ch_wet"], Qr): print(f"  {t:5.1f} {a:.3f} {b:9.1f} {c:9.1f}")

print("\nC3 (Braun tower, staging, economizer share from the tower's leaving water):")
Pc, Qr, Vcw, ok, d = chain(Q + 0 * T, 1., 3, TDB, T)
check("heat balance Q_rej = Q + P_comp + CW pump heat", np.allclose(Qr, Q + d["P_ch_wet"] + ETA_M * d["P_cw_pump"], rtol=1e-9))
check("HX share in [0, 1]", bool(np.all((d["f_hx"] >= 0) & (d["f_hx"] <= 1))))
check("fixed point converged (< 0.05 K)", bool(np.all(d["conv_T"] < .05)))
check("leaving water above wet-bulb", bool(np.all(d["T_cw"] > T)))
check("chiller-only hours: tower water >= 18 C floor", bool(np.all(d["T_cw"][d["econ"] == 0] >= ns["TW_MIN"] - .05)))
w_ctl = evap(Qr, CAP_REJ, 0, TDB, T, d["econ"] > 0); w_floor = evap(Qr, CAP_REJ, 0, TDB, T)
print("  T_wb  econ  f      P_comp kW  fan kW  T_cw C  W0 L/h (18 C floor table)")
for i, t in enumerate(T):
    print(f"  {t:5.1f} {int(d['econ'][i]):4d} {d['f_hx'][i]:.3f} {d['P_ch_wet'][i]:9.1f} {d['P_tower_fan'][i]:7.2f}"
          f" {d['T_cw'][i]:7.2f}  {w_ctl[i]:7.0f} ({w_floor[i]:.0f})")
print("\nC3 chiller curves, staging and limits (corrected reference):")
chiller, cop, cap_ratio = ns["chiller"], ns["cop"], ns["cap_ratio"]
Qs = np.r_[0., np.geomspace(1e-6, .01, 200)[:-1], np.linspace(.01, 1., 2000)] * CAPS["tower"]   # from zero load
for tcd in (18., 25., 31.):
    P_opt = chiller("tower", Qs, None, 3, tcd)
    ns["STAGING"] = "sequential"; P_seq = chiller("tower", Qs, None, 3, tcd); ns["STAGING"] = "optimal"
    check(f"least-power staging <= sequential staging ({tcd:.0f} C)", bool(np.all(P_opt <= P_seq + 1e-9)))
    jump = np.max(np.abs(np.diff(P_opt)) / np.diff(Qs))
    check(f"compressor power continuous in load from 0 ({tcd:.0f} C, max slope {jump:.3f} kW/kW < 0.3)", bool(jump < .3))
    check(f"compressor power nondecreasing in load ({tcd:.0f} C)", bool(np.all(np.diff(P_opt) >= -1e-9)))
lo_ = ns["CURVES"]["vsd"]["plr_lo"] * CAPS["tower"] / ns["N_CH"]
p_lo = chiller("tower", np.array([lo_ * cap_ratio("tower", 25.)]), None, 3, 25.)[0]
p_half = chiller("tower", np.array([.5 * lo_ * cap_ratio("tower", 25.)]), None, 3, 25.)[0]
check(f"below the min part-load ratio the chiller cycles: P(PLR_min / 2) = P(PLR_min) / 2 ({p_half:.2f} vs {p_lo:.2f} kW)",
      abs(p_half - p_lo / 2) < 1e-9)
k = ns["CURVES"]["vsd"]; xa, ya = k["ahri"]
ns["CHWS"] = xa; c_ahri = CAPS["tower"] / chiller("tower", CAPS["tower"] * cap_ratio("tower", ya), None, 3, ya); ns["CHWS"] = CHWS
check(f"rated COP reproduced at the AHRI point (COP {c_ahri:.3f} = 6.1)", abs(c_ahri - 6.1) < 1e-6)
check("capacity = nameplate at design condenser water, derates above it",
      abs(cap_ratio("tower", 29.44) - 1) < 1e-12 and cap_ratio("tower", 33.) < 1 and cap_ratio("air", 41.) < 1)
hot = chain(.95 * CAPS["tower"] + 0 * T[:1], 1., 3, np.array([46.]), np.array([31.]))
check(f"condenser water above 32 C is infeasible (T_cw {hot[4]['T_cw'][0]:.1f} C, ok = {bool(hot[3][0])})",
      bool(hot[4]["T_cw"][0] <= ns["TW_MAX"] or not hot[3][0]))
e0 = chain(Q + 0 * T, 1., 3, TDB, T); ns["DP_HX"] = 50.; e1 = chain(Q + 0 * T, 1., 3, TDB, T); ns["DP_HX"] = 0.
on_ = e0[4]["econ"] > 0
check("plate-HX head raises pump power in free-cooling hours only",
      bool(np.all(e1[4]["P_cw_pump"][on_] > e0[4]["P_cw_pump"][on_]) and np.allclose(e1[4]["P_cw_pump"][~on_], e0[4]["P_cw_pump"][~on_])))
fr = T + APP < 5
print(f"\nFreeze-risk screen (T_wb + approach < 5 C, not modeled): {int(fr.sum())} of {len(T)} test points")
print("\nALL PASS" if not fails else f"\nFAILED: {fails}"); sys.exit(bool(fails))
