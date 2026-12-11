import numpy as np
from types import SimpleNamespace
P_ATM=101.325
CP_W=4.184
CAP=1600.0
# Canonical scalar formulas copied from validate_water_models.py (107–154), comments/docstrings omitted.
def psychrometrics(tdb, twb, patm=P_ATM):
    tdb = np.asarray(tdb, dtype=float)
    twb = np.asarray(twb, dtype=float)
    p_sat = lambda t: 0.61078 * np.exp(17.27 * t / (t + 237.3))
    p_sat_wb = p_sat(twb)
    w_sat_wb = 0.62198 * p_sat_wb / np.maximum(patm - p_sat_wb, 1e-4)
    num = (2501.0 - 2.326 * twb) * w_sat_wb - 1.006 * (tdb - twb)
    den = 2501.0 + 1.86 * tdb - 4.186 * twb
    w_in = np.clip(num / np.maximum(den, 1e-4), 1e-5, 0.05)
    h_in = 1.006 * tdb + w_in * (2501.0 + 1.86 * tdb)
    return w_in, h_in

def h_sat(t, patm=P_ATM):
    p_sat = 0.61078 * np.exp(17.27 * t / (t + 237.3))
    w = 0.62198 * p_sat / np.maximum(patm - p_sat, 1e-4)
    h = 1.006 * t + w * (2501.0 + 1.86 * t)
    return h, w

def invert_h_sat_scalar(h_target, patm=P_ATM):
    lo, hi = -30.0, 100.0
    for _ in range(45):
        mid = 0.5 * (lo + hi)
        h_mid, _ = h_sat(mid, patm)
        if h_mid < h_target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)

v=SimpleNamespace(h_sat=h_sat,psychrometrics=psychrometrics,invert_h_sat_scalar=invert_h_sat_scalar)
# Canonical scalar formulas copied from refine_water_validation.py (35–107).
TDB_DES, TWB_DES, RNG_DES, APP_DES = 35.0, 24.0, 5.0, 4.0
SETPOINT = TWB_DES + APP_DES
N_EXP = -0.6
LG_SWEEP = [1.0, 1.25, 1.5]
CONTROLS = ["setpoint", "fan_max"]

def _hsat(t):
    return v.h_sat(t)[0]

def _wsat(t):
    return v.h_sat(t)[1]

def _bisect(f, lo, hi, it=50):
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
    m_w, g_des, c = cal
    m_w = m_w * flow_frac
    w_in, h_in = (float(x) for x in v.psychrometrics(tdb, twb))
    m_a = g_des
    if control == "setpoint" and _solve_tw_out(q, m_w, g_des, c, twb, h_in) < setpoint:
        g_min = 0.15 * g_des
        if _solve_tw_out(q, m_w, g_min, c, twb, h_in) <= setpoint:
            m_a = g_min
        else:
            m_a = _bisect(lambda m: setpoint - _solve_tw_out(q, m_w, m, c, twb, h_in), g_min, g_des, 40)
    tw_out = _solve_tw_out(q, m_w, m_a, c, twb, h_in)
    _, ntu = _q_capacity(tw_out, q / (m_w * CP_W), m_w, m_a, c, h_in)
    h_out = h_in + q / m_a
    h_se = h_in + (h_out - h_in) / (1 - np.exp(-ntu))
    w_se = _wsat(v.invert_h_sat_scalar(h_se))
    w_out = min(w_se + (w_in - w_se) * np.exp(-ntu), _wsat(v.invert_h_sat_scalar(h_out)))
    evap = m_a * max(w_out - w_in, 0.0) * 3600.0
    return (evap, m_a / g_des, tw_out) if full else (evap, m_a / g_des)
