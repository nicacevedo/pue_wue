"""Self-check tests for the P3-W0-C3 sensitivity experiments ('my_docs_md/Update (Mini report).md', §10); run from bundle root.
  python3 reference_questions.py q1 | q2 | ... | q11    (one test -> Reference_sensitivity/q<k>_*.csv)
  python3 reference_questions.py --plot                 (figures from the CSVs)
Baseline everywhere: tower-only, mild day, $13.50/m3 consumed, 12 h batch delay, re-optimized (same as reference_sensitivity.py)."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

OUT = Path('Reference_sensitivity')
WATER = [0, 2, 5, 10, 13.5, 20, 30, 50, 100, 200]
REF = (3, 0, 3)


# ---------------------------------------------------------------- helpers
def new(*flags):
    from robustness_experiments import load
    M = load('--tower-only', *flags)
    M['HX_FORCE'] = None
    M['JOBS']['CPU batch'] = (M['JOBS']['CPU batch'][0], 12)
    M['LO'], M['HI'] = M['bounds']('CPU batch', M['DX'])
    return M

def wv(M, W):
    """water value W ($/m3 consumed) = scarcity cs + 2 $/m3 withdrawn x 4/3 + 2.5 $/m3 discharged x 1/3; returns cs"""
    M['C_WD'], M['C_DIS'], cs = (2., 2.5, W - 3.5) if W >= 3.5 else (0., 0., W)
    return cs

def day(M, name='mild', L=0, dT=0, price=None):
    tdb, twb, p, web, inf = [np.array(v, float) for v in M['DAYS'][name]]
    return (tdb + dT, twb + dT, p if price is None else price, web*(1 + L/100), inf*(1 + L/100))

def totals(f, price):
    return dict(energy_MWh=f['P_fac'].sum()/1e3, water_m3=f['V_cons'].sum(), peak_MW=f['P_fac'].max()/1e3,
                peak_wd_m3h=f['V_wd'].max(), elec_cost=float(np.dot(price, f['P_fac'])),
                cost=float(np.dot(price, f['P_fac']) + 13.5*f['V_cons'].sum()))   # common yardstick: $13.50/m3

def run(M, d, W=13.5, combo=REF):
    """solve day tuple d with model `combo`; returns (sol, reference flows of that plan, own-model flows) or Nones"""
    M['DAYS']['case'] = d; db, wb = M['use']('case'); cs = wv(M, W)
    sol = M['solve'](*combo, db, wb, cs=cs)
    if sol is None: return None, None, None
    r = M['flows'](*sol, *REF, db, wb, cs=cs)                       # reference re-picks HX per hour
    ok = bool(np.all(r['ok']) and np.max(r['P_fac']) <= M['P_DC_MAX'] + 1e-6)
    r['feasible'] = ok
    f = r if combo == REF else M['flows'](*sol, *combo, db, wb, cs=cs)
    return sol, r, f

def cost_tensor(M, d, W=13.5):
    M['DAYS']['case'] = d; db, wb = M['use']('case'); cs = wv(M, W)
    G = M['flows'](M['xg'], M['gg'], M['sg'], *REF, db, wb, cs)
    c = np.where(M['over'] | ~G['ok'] | (G['P_fac'] > M['P_DC_MAX']), np.inf, G['cost'])
    return c.min(axis=3), G

def plan_cost(M, c):
    kg = M['plan'](c)
    if kg is None: return np.inf, None
    k, g = kg
    return float(c[np.arange(24), k, g].sum()), kg

def save(rows, name):
    pd.DataFrame(rows).to_csv(OUT/f'{name}.csv', index=False); print('saved', name, flush=True)


# ---------------------------------------------------------------- Q1: is the effect bigger than the DP grid error?
def q1():
    rows = []
    cases = [('baseline', {}), ('load -20%', dict(L=-20)), ('load +20%', dict(L=20)), ('temp -7', dict(dT=-7)),
             ('temp +3', dict(dT=3)), ('temp +7', dict(dT=7)), ('load-20 temp-7', dict(L=-20, dT=-7)),
             ('load-20 temp+7', dict(L=-20, dT=7)), ('load+20 temp-7', dict(L=20, dT=-7)), ('load+20 temp+7', dict(L=20, dT=7))]
    for dx in [.01, .005, .0025, .00125]:
        M = new(); M['DX'] = dx; M['LO'], M['HI'] = M['bounds']('CPU batch', dx); M['S'] = M['HI'][-1]
        base_sol = None
        for name, kw in cases + [('flat price', 'flat'), ('water $0', 0), ('water $200', 200)]:
            d = day(M, **kw) if isinstance(kw, dict) else day(M)
            W = 13.5
            if kw == 'flat': d = day(M, price=np.full(24, M['DAYS']['mild'][2].mean()))
            elif not isinstance(kw, dict): W = kw
            sol, r, _ = run(M, d, W)
            row = dict(dx=dx, case=name, **totals(r, d[2]))
            row['obj'] = r['cost'].sum()
            if name == 'baseline': base_sol = sol
            if name == 'temp +3':   # weather rescheduling value: baseline workload schedule kept, HX re-chosen
                web0 = M['DAYS']['mild'][3]; db, wb = M['use']('case')
                rf = M['flows'](sol[0]*0 + base_sol[0], base_sol[1], base_sol[2], *REF, db, wb, cs=10.)
                row['resched_value'] = rf['cost'].sum() - r['cost'].sum()
            rows.append(row); print(dx, name, flush=True)
    save(rows, 'q1_grid')


# ---------------------------------------------------------------- Q2: unique or flat optimum?
def q2():
    M = new(); rows = []
    p0 = M['DAYS']['mild'][2]
    for name, d in [('baseline price', day(M)), ('flat price', day(M, price=np.full(24, p0.mean())))]:
        c, G = cost_tensor(M, d)
        J, (k, g) = plan_cost(M, c)
        pauses = np.flatnonzero(g == 0)
        for h in pauses:                                          # forbid one pause hour at a time
            c2 = c.copy(); c2[h, :, 0] = np.inf; J2, (k2, g2) = plan_cost(M, c2)
            rows.append(dict(case=name, test=f'no pause at {h}', extra_cost=J2 - J,
                             new_pauses=','.join(map(str, np.flatnonzero(g2 == 0)))))
        busy = int(np.argmax(k))                                  # forbid batch work in its busiest hour
        c2 = c.copy(); c2[busy, 1:, :] = np.inf; J2, _ = plan_cost(M, c2)
        rows.append(dict(case=name, test=f'no batch at {busy} (busiest, {k[busy]*M["DX"]:.2f} load-h)', extra_cost=J2 - J))
        # every alternative schedule within $1: count distinct pause sets that cost < J + 1
        alts = set()
        for h1 in range(24):
            c2 = c.copy(); c2[h1, :, 0] = np.inf
            for h2 in pauses:
                c3 = c2.copy(); c3[h2, :, 0] = np.inf; J3, kg3 = plan_cost(M, c3)
                if kg3 is not None and J3 - J < 1: alts.add(tuple(np.flatnonzero(kg3[1] == 0)))
        rows.append(dict(case=name, test='pause sets within $1 of optimum', extra_cost=np.nan,
                         new_pauses=' | '.join(','.join(map(str, a)) for a in sorted(alts))))
    save(rows, 'q2_flat')


# ---------------------------------------------------------------- Q3: is the model valid at the extremes?
def q3():
    rows = []
    for clamp in [False, True]:
        M = new(); M['CHWS_CLAMP'] = clamp
        for dT in [-7, -3, 0, 3, 7, 11, 15]:
            d = day(M, dT=dT); sol, r, _ = run(M, d)
            twb, tdb = d[1], d[0]
            rows.append(dict(chws_clamp=clamp, dT=dT, **totals(r, d[2]), twb_min=twb.min(), twb_max=twb.max(),
                             tdb_max=tdb.max(), h_twb_below_0=int((twb < 0).sum()),
                             h_twb_above_24=int((twb > 24).sum()),       # tower calibrated at T_wb 24 C
                             h_hx=int((r['tower_app'] > 0).sum())))
            print(clamp, dT, flush=True)
    save(rows, 'q3_extremes')


# ---------------------------------------------------------------- Q4: is one mild day representative?
def q4():
    rows = []
    for flags, days in [((), ['cold', 'mild', 'shoulder', 'hot-dry', 'hot-humid']),
                        (('--real',), None)]:
        M = new(*flags)
        for name in days or list(M['DAYS'])[:5]:
            p0 = np.array(M['DAYS'][name][2], float)
            tests = [('base', {}), ('load -20%', dict(L=-20)), ('load +20%', dict(L=20)), ('temp -3', dict(dT=-3)),
                     ('temp +3', dict(dT=3)), ('flat price', dict(price=np.full(24, p0.mean()))),
                     ('price peak +6 h', dict(price=np.roll(p0, 6)))]
            for t, kw in tests:
                sol, r, _ = run(M, day(M, name, **kw))
                rows.append(dict(day=name, kind='test', test=t, W=13.5, feasible=sol is not None,
                                 **(totals(r, day(M, name, **kw)[2]) if sol is not None else {})))
            for W in WATER:
                sol, r, _ = run(M, day(M, name), W)
                rows.append(dict(day=name, kind='tradeoff', test='water value', W=W, feasible=sol is not None,
                                 **(totals(r, p0) if sol is not None else {})))
            print(name, flush=True)
    save(rows, 'q4_days')


# ---------------------------------------------------------------- Q5: does the midnight cutoff create artifacts?
def q5():
    rows = []
    for cut in [0, 6, 12, 18]:                                    # planning day starts at this clock hour
        M = new()
        arr = M['JOBS']['CPU batch'][0]
        M['JOBS']['CPU batch'] = (np.roll(arr, -cut), 12); M['LO'], M['HI'] = M['bounds']('CPU batch', M['DX'])
        for L in [0, 20, 30, 35, 40, 50]:
            d = tuple(np.roll(v, -cut) for v in day(M, L=L))
            sol, r, _ = run(M, d)
            row = dict(cutoff=cut, L=L, feasible=sol is not None)
            if sol is not None:
                row.update(totals(r, d[2]), pauses_clock=','.join(str((h + cut) % 24) for h in np.flatnonzero(sol[1] == 0)))
            rows.append(row); print(cut, L, flush=True)
    save(rows, 'q5_cutoff')


# ---------------------------------------------------------------- Q6: does a fixed 4 K approach hide a lever?
def q6():
    rows = []
    for tower, flags in [('fixed 4 K', ()), ('joint approach', ('--joint-tower',))]:
        M = new(*flags)
        for name in ['cold', 'mild', 'shoulder', 'hot-dry', 'hot-humid']:
            for W in WATER:
                sol, r, _ = run(M, day(M, name), W)
                rows.append(dict(tower=tower, day=name, sweep='water', x=W, feasible=sol is not None,
                                 **(totals(r, day(M, name)[2]) if sol is not None else {})))
        for dT in [-7, -5, -3, -1, 0, 1, 3, 5, 7, 9, 11, 13, 15]:
            sol, r, _ = run(M, day(M, dT=dT))
            rows.append(dict(tower=tower, day='mild', sweep='temp', x=dT, feasible=sol is not None,
                             **(totals(r, day(M)[2]) if sol is not None else {})))
        print(tower, flush=True)
    save(rows, 'q6_joint')


# ---------------------------------------------------------------- Q7: are the input ranges realistic?
def q7():
    R = pd.read_csv('Real Traces for Simulation/historical_inputs_2024.csv'); R['date'] = R.time_local.str[:10]
    M = new('--real'); rows = []
    for dname, (tdb, twb, p, web, inf) in M['DAYS'].items():
        rows.append(dict(day=dname, twb_mean=twb.mean(), twb_swing=np.ptp(twb), web_mean=web.mean(), inf_mean=inf.mean(),
                         price_mean=p.mean(), price_spread=np.ptp(p)))
    S = new(); tdb, twb, p, web, inf = S['DAYS']['mild']
    rows.append(dict(day='synthetic mild', twb_mean=twb.mean(), twb_swing=np.ptp(twb), web_mean=web.mean(),
                     inf_mean=inf.mean(), price_mean=p.mean(), price_spread=np.ptp(p)))
    save(rows, 'q7_ranges')


# ---------------------------------------------------------------- Q9: how much does perfect foresight inflate value?
def ar1(rng, n=24, rho=.8):
    e = np.zeros(n); e[0] = rng.normal()
    for t in range(1, n): e[t] = rho*e[t-1] + np.sqrt(1 - rho**2)*rng.normal()
    return e

def realize(M, sol, fc, act):
    """plan made on forecast fc, run on actual act: batch amounts and training kept, HX re-chosen hourly"""
    x, g, s = sol
    x_act = act[3] + (x - fc[3])                                   # same batch work on top of the actual web load
    M['DAYS']['case'] = act; db, wb = M['use']('case'); cs = wv(M, 13.5)
    f = M['flows'](np.minimum(x_act, M['XMAX']), g, s, *REF, db, wb, cs=cs)
    cpu_ok = bool(np.all(x_act <= M['XMAX'] + 1e-9))
    pow_ok = bool(np.all(f['ok']) and np.max(f['P_fac']) <= M['P_DC_MAX'] + 1e-6)
    return f, cpu_ok, pow_ok

def q9():
    M = new(); rng = np.random.default_rng(0); rows = []
    act = day(M); sol_pf, r_pf, _ = run(M, act); J_pf = totals(r_pf, act[2])['cost']
    SIG = dict(temp=1.5, load=.05, price=.15)                    # forecast error: degC, fraction, fraction (AR(1), rho .8)
    for kind in ['temp', 'load', 'price', 'all']:
        for i in range(40):
            e = {k: ar1(rng)*SIG[k] for k in SIG}
            if kind != 'all': e = {k: (v if k == kind else 0*v) for k, v in e.items()}
            fc = (act[0] + e['temp'], act[1] + e['temp'], act[2]*(1 + e['price']), act[3]*(1 + e['load']), act[4]*(1 + e['load']))
            sol, _, _ = run(M, fc)
            if sol is None: rows.append(dict(kind=kind, i=i, planned=False)); continue
            f, cpu_ok, pow_ok = realize(M, sol, fc, act)
            rows.append(dict(kind=kind, i=i, planned=True, cpu_ok=cpu_ok, pow_ok=pow_ok,
                             regret=totals(f, act[2])['cost'] - J_pf))
    for shift in [-2, -1, 1, 2]:                                   # actual price peak arrives earlier/later than planned
        a = (act[0], act[1], np.roll(act[2], shift), act[3], act[4])
        _, r, _ = run(M, a); Jpf = totals(r, a[2])['cost']
        f, cpu_ok, pow_ok = realize(M, sol_pf, act, a)
        rows.append(dict(kind=f'peak {shift:+d} h', i=0, planned=True, cpu_ok=cpu_ok, pow_ok=pow_ok,
                         regret=totals(f, a[2])['cost'] - Jpf))
    # value of rescheduling at all: plan that ignores the price (batch on arrival, training pauses where cheapest in water)
    rows.append(dict(kind='perfect foresight cost', i=0, planned=True, regret=J_pf))
    save(rows, 'q9_foresight')


# ---------------------------------------------------------------- Q10: do the simple models show the same sensitivities?
MODELS = [(3, 0, 3), (3, 0, 2), (3, 0, 1), (3, 1, 3), (3, 3, 3), (3, 4, 3), (1, 0, 3)]
def q10():
    M = new(); rows = []
    p0 = M['DAYS']['mild'][2]
    tests = [('base', {}, 13.5), ('load +20%', dict(L=20), 13.5), ('temp -7', dict(dT=-7), 13.5), ('temp +7', dict(dT=7), 13.5),
             ('flat price', dict(price=np.full(24, p0.mean())), 13.5)] + [(f'water ${W:g}', {}, W) for W in WATER]
    for combo in MODELS:
        for t, kw, W in tests:
            d = day(M, **kw); sol, r, f = run(M, d, W, combo)
            row = dict(model='P%d-W%d-C%d' % combo, test=t, W=W, planned=sol is not None)
            if sol is not None:
                row.update({f'pred_{k}': v for k, v in totals(f, d[2]).items()})
                row.update({f'true_{k}': v for k, v in totals(r, d[2]).items()}, true_feasible=r['feasible'])
            rows.append(row)
        print(combo, flush=True)
    save(rows, 'q10_models')


# ---------------------------------------------------------------- Q11: is hourly peak withdrawal the right metric?
def q11():
    M = new(); rows = []
    d = day(M); c, _ = cost_tensor(M, d)
    J0, (k0, g0) = plan_cost(M, c)
    sol0, r0, _ = run(M, d); peak0 = r0['V_wd'].max(); T0 = totals(r0, d[2])
    modes = {}
    for hf in [True, False]:                                      # both HX modes, so the cap can force a switch
        M['HX_FORCE'] = hf; ch, G = cost_tensor(M, d); modes[hf] = (ch, G['V_wd'][..., 0])
    M['HX_FORCE'] = None
    for frac in [1., .95, .9, .85, .8, .75, .7]:
        cap = frac*peak0
        cm = {hf: np.where(v > cap + 1e-9, np.inf, ch) for hf, (ch, v) in modes.items()}
        c2 = np.minimum(cm[True], cm[False])
        J, kg = plan_cost(M, c2)
        row = dict(cap=frac, cap_m3h=cap, feasible=kg is not None)
        if kg is not None:
            k, g = kg; x = M['BASE'] + M['DX']*k; db, wb = M['use']('case')
            hx = cm[True][np.arange(24), k, g] <= cm[False][np.arange(24), k, g]
            f = M['flows'](x, g, np.ones(24), *REF, db, wb, cs=10., mode=np.where(hx, 4., 0.))
            row.update(totals(f, d[2]), obj_extra=J - J0, hx_hours=int(hx.sum()), pauses=','.join(map(str, np.flatnonzero(g == 0))))
        rows.append(row); print(frac, flush=True)
    rows.append(dict(cap='baseline', **T0))
    save(rows, 'q11_peakcap')


# ---------------------------------------------------------------- figures
def plot():
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size': 9})
    DAYC = {'cold': '#2166ac', 'mild': '#333333', 'shoulder': '#7b3294', 'hot-dry': '#e0734f', 'hot-humid': '#b2182b'}
    DAYS_ST = {'cold': dict(ls='--', marker='o'), 'mild': dict(ls='-', marker='D', lw=2.4),
               'shoulder': dict(ls='-.', marker='s'), 'hot-dry': dict(ls=':', marker='^', mfc='white'),
               'hot-humid': dict(ls='--', marker='v')}

    # ---- Q4: other days (trade-off + tornado heatmap)
    D = pd.read_csv(OUT/'q4_days.csv')
    fig = plt.figure(figsize=(13, 4.6), layout='constrained'); gs = fig.add_gridspec(1, 3, width_ratios=[1, 1.15, 1.15])
    ax = fig.add_subplot(gs[0])
    nyc = [d for d in D.day.unique() if d.startswith('2024')]
    for name in list(DAYC) + nyc:
        d = D[(D.day == name) & (D.kind == 'tradeoff') & D.feasible].sort_values('W')
        if d.empty: continue
        dW, dC = d.water_m3.iloc[0] - d.water_m3, d.elec_cost - d.elec_cost.iloc[0]
        if name in DAYC:
            kw = dict(color=DAYC[name], lw=1.5, ms=4.5); kw.update(DAYS_ST[name]); ax.plot(100*dW/d.water_m3.iloc[0], dC, label=name, **kw)
        else:
            ax.plot(100*dW/d.water_m3.iloc[0], dC, color='#999999', lw=1, alpha=.8, label='NYC May 13–17' if name == nyc[0] else None)
    ax.set_xlabel('Water saved vs own \\$0 point (%)'); ax.set_ylabel('Extra electricity cost (\\$/day)')
    ax.set_title('Water value \\$0→\\$200: how much water can be bought', fontsize=9.5, loc='left')
    ax.legend(fontsize=7.5, frameon=False); ax.grid(alpha=.25); ax.spines[['top', 'right']].set_visible(False)
    T = D[D.kind == 'test']
    order = list(DAYC) + nyc
    tests = ['load -20%', 'load +20%', 'temp -3', 'temp +3', 'flat price', 'price peak +6 h']
    for j, (col, title) in enumerate([('water_m3', 'Water change vs that day (%)'), ('energy_MWh', 'Electricity change vs that day (%)')]):
        ax = fig.add_subplot(gs[j + 1]); V = np.full((len(order), len(tests)), np.nan)
        for i, name in enumerate(order):
            b = T[(T.day == name) & (T.test == 'base')][col].iloc[0]
            for jj, t in enumerate(tests):
                v = T[(T.day == name) & (T.test == t)]
                if len(v) and v.feasible.iloc[0]: V[i, jj] = 100*(v[col].iloc[0]/b - 1)
        lim = 15
        from matplotlib.colors import TwoSlopeNorm
        ax.imshow(np.ma.masked_invalid(V), cmap='RdBu_r', norm=TwoSlopeNorm(0, -lim, lim), aspect='auto'); ax.set_facecolor('#e6e6e6')
        for i in range(V.shape[0]):
            for jj in range(V.shape[1]):
                ax.text(jj, i, 'infeas.' if np.isnan(V[i, jj]) else f'{V[i, jj]:+.1f}', ha='center', va='center', fontsize=7.5,
                        color='white' if abs(np.nan_to_num(V[i, jj])) > .6*lim else '#222222')
        ax.set_xticks(range(len(tests))); ax.set_xticklabels(tests, rotation=30, ha='right')
        ax.set_yticks(range(len(order))); ax.set_yticklabels([o.replace('2024-', 'NYC ') for o in order])
        ax.set_title(title, fontsize=9.5, loc='left')
        for s in ax.spines.values(): s.set_visible(False)
    fig.suptitle('Q4. Same tests on 5 synthetic days + 5 real NYC days (tower-only, re-optimized)', fontsize=10.5)
    fig.savefig(OUT/'q4_days.png', dpi=170); plt.close(fig)

    # ---- Q6: fixed vs joint tower approach
    D = pd.read_csv(OUT/'q6_joint.csv'); D = D[D.feasible]
    fig, axes = plt.subplots(1, 3, figsize=(13, 4), layout='constrained')
    ax = axes[0]
    for name in DAYC:
        for tower, ls, mfc in [('fixed 4 K', ':', 'white'), ('joint approach', '-', None)]:
            d = D[(D.tower == tower) & (D.day == name) & (D.sweep == 'water')].sort_values('x')
            f0 = D[(D.tower == 'fixed 4 K') & (D.day == name) & (D.sweep == 'water') & (D.x == 0)]
            ax.plot(100*(d.water_m3/f0.water_m3.iloc[0] - 1), d.elec_cost - f0.elec_cost.iloc[0],
                    color=DAYC[name], ls=ls, marker=DAYS_ST[name]['marker'], ms=4, mfc=mfc, lw=1.4,
                    label=f'{name}' if tower == 'joint approach' else None)
    ax.plot([], [], color='#555', ls=':', marker='o', mfc='white', label='fixed 4 K (dotted)'); ax.plot([], [], color='#555', ls='-', label='joint (solid)')
    ax.set_xlabel('Water vs fixed-4 K \\$0 point (%)'); ax.set_ylabel('Electricity cost vs fixed-4 K \\$0 point (\\$/day)')
    ax.set_title('Water value \\$0→\\$200, both towers', fontsize=9.5, loc='left'); ax.legend(fontsize=7, frameon=False, ncol=2)
    for ax, col, lab in [(axes[1], 'water_m3', 'Water consumed (m³/day)'), (axes[2], 'energy_MWh', 'Facility electricity (MWh/day)')]:
        for tower, ls, c in [('fixed 4 K', ':', '#999999'), ('joint approach', '-', '#333333')]:
            d = D[(D.tower == tower) & (D.sweep == 'temp')].sort_values('x')
            ax.plot(d.x, d[col], ls=ls, color=c, marker='o', ms=4, mfc='white' if ls == ':' else c, lw=1.6, label=tower)
        ax.set_xlabel('Temperature offset, mild day (°C)'); ax.set_ylabel(lab); ax.legend(fontsize=7.5, frameon=False)
        ax.set_title(f'Temperature sweep at \\$13.50: {lab.split(" (")[0].lower()}', fontsize=9.5, loc='left')
    for ax in axes: ax.grid(alpha=.25); ax.spines[['top', 'right']].set_visible(False)
    fig.suptitle('Q6. Letting the optimizer pick the tower approach (2–10 K) every hour vs fixed 4 K', fontsize=10.5)
    fig.savefig(OUT/'q6_joint.png', dpi=170); plt.close(fig)

    # ---- Q8: net water with the power plant (break-even grid water intensity)
    rows = []
    for g in ['load', 'temp', 'price']:
        T = pd.read_csv(OUT/f'tradeoff_{g}.csv'); T = T[T.feasible]
        for s, d in T.groupby('scenario', sort=False):
            d = d.set_index('W'); dW = d.water_m3[0] - d.water_m3[200]; dE = 1e3*(d.energy_MWh[200] - d.energy_MWh[0])
            rows.append(dict(label=f'{g}: {s}', dW=dW, dE=dE))
    Q4 = pd.read_csv(OUT/'q4_days.csv'); Q4 = Q4[(Q4.kind == 'tradeoff') & Q4.feasible]
    for s, d in Q4.groupby('day', sort=False):
        if s == 'mild': continue
        d = d.set_index('W'); rows.append(dict(label=f'day: {s.replace("2024-", "NYC ")}', dW=d.water_m3[0] - d.water_m3[200],
                                                dE=1e3*(d.energy_MWh[200] - d.energy_MWh[0])))
    B = pd.DataFrame(rows).drop_duplicates('label'); B = B[~B.label.isin(['temp: baseline', 'price: baseline'])]
    B['label'] = B.label.replace({'load: baseline': 'mild baseline'})
    B['omega'] = np.where(B.dE > 0, 1e3*B.dW/B.dE, np.inf)               # L/kWh at which net consumption = 0
    B.to_csv(OUT/'q8_netwater.csv', index=False)
    B = B.iloc[::-1]
    fig, ax = plt.subplots(figsize=(7.5, 6.2), layout='constrained')
    y = np.arange(len(B)); v = np.minimum(B.omega, 60)
    ax.barh(y, v, color=['#bbbbbb' if np.isinf(o) else ('#b2182b' if o < 3.84 else '#4f9bd1') for o in B.omega], height=.65)
    for i, (o, dW) in enumerate(zip(B.omega, B.dW)):
        ax.text(min(o, 60) + .8, i, 'kWh falls too: always a net saving' if np.isinf(o) else (f'{o:.0f} (kWh barely moves)' if o > 60 else f'{o:.1f}'),
                va='center', fontsize=7.5)
    for x, lab, ls in [(.24, 'NY grid 0.24 (consumption)', '-'), (3.84, '3.84 with hydro evaporation', '--'),
                       (37*3/4, '27.8 = 37 withdrawal ÷ 4/3', ':')]:
        ax.axvline(x, color='#333333', ls=ls, lw=1)
    ax.plot([], [], color='#333333', ls='-', lw=1, label='NY grid, consumption: 0.24 L/kWh')
    ax.plot([], [], color='#333333', ls='--', lw=1, label='… with hydro evaporation: 3.84 L/kWh')
    ax.plot([], [], color='#333333', ls=':', lw=1, label='withdrawal: 37 L/kWh ÷ 4/3 = 27.8')
    ax.legend(fontsize=7.5, frameon=True, loc='upper right', framealpha=.95)
    ax.set_yticks(y); ax.set_yticklabels(B.label); ax.set_xlim(0, 75)
    ax.set_xlabel('Break-even grid water intensity ω* = m³ saved on site / kWh added  (L/kWh)')
    ax.set_title('Q8. Water value \\$0→\\$200: grid must use less than ω* L/kWh for the saving to be real\n'
                 'red: lost if hydro evaporation counts; dotted line: withdrawal break-even', fontsize=9.5, loc='left')
    ax.grid(axis='x', alpha=.25); ax.spines[['top', 'right']].set_visible(False)
    fig.savefig(OUT/'q8_netwater.png', dpi=170); plt.close(fig)

    # ---- Q9: forecast errors
    F = pd.read_csv(OUT/'q9_foresight.csv'); J = F[F.kind == 'perfect foresight cost'].regret.iloc[0]
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8), layout='constrained', gridspec_kw=dict(width_ratios=[1.6, 1]))
    ax = axes[0]; kinds = ['temp', 'load', 'price', 'all']; labs = ['temperature\nσ 1.5 °C', 'load\nσ 5%', 'price\nσ 15%', 'all three']
    for i, k in enumerate(kinds):
        d = F[(F.kind == k) & F.planned]; ok = d.cpu_ok & d.pow_ok
        jit = np.random.default_rng(i).uniform(-.15, .15, len(d))
        ax.scatter(i + jit[ok.values], d.regret[ok], s=14, color='#333333', alpha=.7)
        ax.text(i, -9, f'{(~ok).sum()}/{len(d)} plans break\nthe CPU limit', ha='center', va='top', fontsize=7.5,
                color='#b2182b' if (~ok).sum() else '#555555')
    ax.set_ylim(-22, 115)
    ax.axhline(62, color='#1b9e77', ls='--', lw=1); ax.text(3.45, 62, 'value of 12 h flexibility (\\$62)', fontsize=7.5, color='#1b9e77', va='bottom', ha='right')
    ax.set_xticks(range(4)); ax.set_xticklabels(labs); ax.set_ylabel('Extra cost vs perfect foresight (\\$/day)')
    ax.set_title('Plan on a noisy forecast (40 draws each), run on the real day (dots: plans that stay feasible)', fontsize=9, loc='left')
    ax = axes[1]; d = F[F.kind.str.startswith('peak')]
    ax.bar(d.kind, d.regret, color=['#4f9bd1', '#4f9bd1', '#e0734f', '#e0734f'])
    for i, v in enumerate(d.regret): ax.text(i, v + .5, f'\\${v:.0f}', ha='center', fontsize=8)
    ax.set_ylabel('Extra cost vs perfect foresight (\\$/day)'); ax.set_title('Price peak arrives earlier/later than planned', fontsize=9, loc='left')
    for ax in axes: ax.grid(axis='y', alpha=.25); ax.spines[['top', 'right']].set_visible(False)
    fig.suptitle(f'Q9. Cost of not knowing the day exactly (perfect-foresight cost \\${J:,.0f}/day)', fontsize=10.5)
    fig.savefig(OUT/'q9_foresight.png', dpi=170); plt.close(fig)

    # ---- Q10: simple models, predicted vs true
    Q = pd.read_csv(OUT/'q10_models.csv')
    models = [m for m in Q.model.unique()]
    COL = dict(zip(models, ['#333333', '#7b3294', '#b2182b', '#1b9e77', '#d95f02', '#4f9bd1', '#a6761d']))
    MK = dict(zip(models, ['D', 'o', 's', '^', 'v', 'P', 'X']))
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.6), layout='constrained', gridspec_kw=dict(width_ratios=[1.2, 1]))
    ax = axes[0]; tests = ['load +20%', 'temp -7', 'temp +7', 'flat price']
    for j, m in enumerate(models):
        b = Q[(Q.model == m) & (Q.test == 'base')].iloc[0]
        for i, t in enumerate(tests):
            r = Q[(Q.model == m) & (Q.test == t)].iloc[0]
            pred = 100*(r.pred_water_m3/b.pred_water_m3 - 1); true = 100*(r.true_water_m3/Q[(Q.model == 'P3-W0-C3') & (Q.test == 'base')].true_water_m3.iloc[0] - 1)
            ref = 100*(Q[(Q.model == 'P3-W0-C3') & (Q.test == t)].true_water_m3.iloc[0]/Q[(Q.model == 'P3-W0-C3') & (Q.test == 'base')].true_water_m3.iloc[0] - 1)
            yy = i + (j - (len(models) - 1)/2)*.11
            ax.plot([pred], [yy], marker=MK[m], color=COL[m], ls='none', ms=6, label=m if i == 0 else None)
        ax.axhline(i + .5, color='#eeeeee', lw=.8) if False else None
    for i, t in enumerate(tests):
        ref = 100*(Q[(Q.model == 'P3-W0-C3') & (Q.test == t)].true_water_m3.iloc[0]/Q[(Q.model == 'P3-W0-C3') & (Q.test == 'base')].true_water_m3.iloc[0] - 1)
        ax.plot([ref, ref], [i - .45, i + .45], color='#333333', lw=1, ls='--')
    ax.axvline(0, color='#999999', lw=.8); ax.set_yticks(range(len(tests))); ax.set_yticklabels(tests); ax.invert_yaxis()
    ax.set_xlabel('Predicted water change vs own baseline (%)   (dashed = reference P3-W0-C3)')
    ax.set_title('What each model predicts for each input change', fontsize=9.5, loc='left'); ax.legend(fontsize=7, frameon=False, ncol=2)
    ax = axes[1]
    b_true = Q[(Q.model == 'P3-W0-C3') & (Q.test == 'water $0')]
    for m in models:
        d = Q[(Q.model == m) & Q.test.str.startswith('water') & Q.planned].sort_values('W')
        dW_pred = d.pred_water_m3.iloc[0] - d.pred_water_m3; dW_true = d.true_water_m3.iloc[0] - d.true_water_m3
        ax.plot(d.W, dW_pred, color=COL[m], marker=MK[m], ms=4, lw=1, ls=':', mfc='white')
        ax.plot(d.W, dW_true, color=COL[m], marker=MK[m], ms=4, lw=1.6, label=m)
    ax.set_xscale('symlog', linthresh=5); ax.set_xticks([0, 5, 10, 20, 50, 100, 200]); ax.set_xticklabels(['0', '5', '10', '20', '50', '100', '200'])
    ax.set_xlabel('Water value (\\$/m³)'); ax.set_ylabel('Water saved vs own \\$0 plan (m³/day)')
    ax.set_title('Trade-off: predicted (dotted) vs true when run on the reference (solid)', fontsize=9.5, loc='left')
    ax.legend(fontsize=7, frameon=False)
    for ax in axes: ax.grid(alpha=.25); ax.spines[['top', 'right']].set_visible(False)
    fig.suptitle('Q10. Do the simple models see the same sensitivities? (mild day, each model plans with its own equations)', fontsize=10.5)
    fig.savefig(OUT/'q10_models.png', dpi=170); plt.close(fig)


if __name__ == '__main__':
    a = sys.argv[1]
    plot() if a == '--plot' else globals()[a]()
