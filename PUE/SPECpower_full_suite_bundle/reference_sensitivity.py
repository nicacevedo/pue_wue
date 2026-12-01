"""One-input-at-a-time P3-W0-C3 tower-only experiments; run from bundle root.
`--plot` redraws the figures from the saved CSVs without re-solving."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from robustness_experiments import load

OUT = Path('Reference_sensitivity'); OUT.mkdir(exist_ok=True)
M = load('--tower-only')
H = np.arange(24)
tdb, twb, price, web, inf = [np.array(x, copy=True) for x in M['DAYS']['mild']]
scenarios = [('Baseline', 'Base', tdb, twb, price, web, inf)]
for name, shift in [('Earlier 6 h', -6), ('Earlier 3 h', -3), ('Later 3 h', 3), ('Later 6 h', 6)]:
    scenarios.append(('Load timing', name, tdb, twb, price, np.roll(web, shift), np.roll(inf, shift)))
for name, factor in [('-20%', .8), ('-10%', .9), ('+10%', 1.1), ('+20%', 1.2)]:
    scenarios.append(('Load level', name, tdb, twb, price, web*factor, inf*factor))
for name, factor in [('Low', .5), ('High', 2.)]:
    scenarios.append(('Price level', name, tdb, twb, price*factor, web, inf))
for name, p in [('Flat', np.full(24, price.mean())), ('Peak earlier', np.roll(price, -6)), ('Peak later', np.roll(price, 6))]:
    scenarios.append(('Price shape', name, tdb, twb, p, web, inf))
for name, offset in [('-7 °C', -7), ('-3 °C', -3), ('+3 °C', 3), ('+7 °C', 7)]:
    scenarios.append(('Temperature level', name, tdb + offset, twb + offset, price, web, inf))
for name, shift in [('Earlier 6 h', -6), ('Earlier 3 h', -3), ('Later 3 h', 3), ('Later 6 h', 6)]:
    scenarios.append(('Temperature timing', name, np.roll(tdb, shift), np.roll(twb, shift), price, web, inf))
scenarios.append(('Objective', 'Electricity only', tdb, twb, price, web, inf))
scenarios.append(('Cooling control', 'HX off', tdb, twb, price, web, inf))
for delay in (6, 24):
    scenarios.append(('Batch deadline', f'{delay} h', tdb, twb, price, web, inf))

hourly, totals = [], []
baseline_batch = baseline_training = None
PLOT_ONLY = '--plot' in sys.argv
for group, name, db, wb, pr, b, q in ([] if PLOT_ONLY else scenarios):
    M['DAYS']['case'] = (db, wb, pr, b, q)
    db, wb = M['use']('case')
    electricity_only = group == 'Objective'
    M['HX_FORCE'] = False if group == 'Cooling control' else None
    batch_arrivals = M['JOBS']['CPU batch'][0]
    delay = int(name.split()[0]) if group == 'Batch deadline' else 12
    M['JOBS']['CPU batch'] = (batch_arrivals, delay)
    M['LO'], M['HI'] = M['bounds']('CPU batch', M['DX'])
    M['C_WD'], M['C_DIS'] = (0., 0.) if electricity_only else (2., 2.5)
    cs = 0. if electricity_only else 10.
    sol = M['solve'](3, 0, 3, db, wb, cs=cs)
    if sol is None:
        totals.append(dict(group=group, scenario=name, feasible=False)); print(group, name, 'infeasible', flush=True); continue
    x, g, s = sol
    f = M['flows'](*sol, 3, 0, 3, db, wb, cs=cs)
    assert np.all(f['ok']) and np.max(f['P_fac']) <= M['P_DC_MAX'] + 1e-6
    assert abs(np.sum(g)-20) < 1e-8 and abs(np.sum(x-b)-3.6) < .01
    if group == 'Baseline':
        baseline_batch, baseline_training = x-b, g.copy()
    fixed = M['flows'](b+baseline_batch, baseline_training, s, 3, 0, 3, db, wb, cs=cs)
    fixed_cumulative = np.rint(np.cumsum(baseline_batch)/M['DX']).astype(int)
    fixed_ok = bool(np.all(fixed['ok']) and np.all(fixed['P_fac'] <= M['P_DC_MAX']+1e-6)
                    and np.all(b+baseline_batch <= M['XMAX']+1e-9)
                    and np.all(fixed_cumulative >= M['LO']) and np.all(fixed_cumulative <= M['HI']))
    d = pd.DataFrame(dict(group=group, scenario=name, hour=H, T_db=db, T_wb=wb, price=pr, web=b, inference=q,
                          batch_arrivals=M['JOBS']['CPU batch'][0], batch=x-b, training=g, P_IT=f['P_IT'], P_fac=f['P_fac'], water=f['V_cons'],
                          hx=(f['tower_app'] > 0).astype(int), phi=f['f_hx'], cost=f['cost']))
    hourly.append(d)
    totals.append(dict(group=group, scenario=name, feasible=True, energy_MWh=f['P_fac'].sum()/1000,
                       it_MWh=f['P_IT'].sum()/1000, water_m3=f['V_cons'].sum(), cost=f['cost'].sum(),
                       electricity_cost=np.dot(pr, f['P_fac']), common_cost=np.dot(pr, f['P_fac'])+13.5*f['V_cons'].sum(), hx_hours=int((f['tower_app'] > 0).sum()),
                       training_off=','.join(map(str, H[g == 0])), batch_mean_hour=np.dot(H,x-b)/(x-b).sum(),
                       batch_shift_load_hours=np.abs((x-b)-baseline_batch).sum()/2,
                       fixed_schedule_feasible=fixed_ok, fixed_schedule_cost=float(fixed['cost'].sum()) if fixed_ok else np.nan,
                       rescheduling_saving=float(fixed['cost'].sum()-f['cost'].sum()) if fixed_ok else np.nan))
    print(group, name, 'done', flush=True)
if PLOT_ONLY:
    T, D = pd.read_csv(OUT/'totals.csv'), pd.read_csv(OUT/'hourly.csv')
else:
    T=pd.DataFrame(totals); D=pd.concat(hourly,ignore_index=True)
    T.to_csv(OUT/'totals.csv', index=False); D.to_csv(OUT/'hourly.csv', index=False)

# ---------- figures ----------
plt.rcParams.update({'axes.spines.top': False, 'axes.spines.right': False, 'font.size': 9})
BASE_C = '#333333'
DIVERGING = ['#2166ac', '#4f9bd1', '#e0734f', '#b2182b']  # lower/earlier = blue, higher/later = red
# strong case = dashed + filled marker, mild case = dotted + hollow marker, baseline = thick solid (no marker)
STYLES = [dict(ls='--', marker='o'), dict(ls=':', marker='v', mfc='white'), dict(ls=':', marker='^', mfc='white'), dict(ls='--', marker='s')]
base = D[D.group == 'Baseline']

def case(group, name):
    return D[(D.group == group) & (D.scenario == name)]

# 1) one figure per input experiment: changed input, facility power, water, and the decision that responds
for group, input_col, ylabel, decision, dlabel, filename, note in [
        ('Load level', 'web', 'CPU web load\n(fleet fraction)', 'batch', 'CPU batch run\n(fleet fraction)', 'load_level.png', 'GPU inference is scaled by the same factor'),
        ('Load timing', 'web', 'CPU web load\n(fleet fraction)', 'batch', 'CPU batch run\n(fleet fraction)', 'load_timing.png', 'GPU inference is shifted by the same hours'),
        ('Temperature level', 'T_wb', 'Wet-bulb (°C)', 'phi', 'Free-cooling share\nof heat (φ)', 'temperature_level.png', 'dry-bulb gets the same offset'),
        ('Temperature timing', 'T_wb', 'Wet-bulb (°C)', 'phi', 'Free-cooling share\nof heat (φ)', 'temperature_timing.png', 'dry-bulb is shifted by the same hours')]:
    names = list(D.loc[D.group == group, 'scenario'].unique())
    fig, axes = plt.subplots(4, 1, figsize=(8, 8.4), sharex=True, layout='constrained')
    series = [(n, case(group, n), dict(color=c, lw=1.5, ms=4.5, markevery=(k % 3, 3), **st))
              for k, (n, c, st) in enumerate(zip(names, DIVERGING, STYLES))]
    series += [('Baseline', base, dict(color=BASE_C, lw=2.6, zorder=1))]
    for name, d, kw in series:
        axes[0].plot(d.hour, d[input_col], label=name, **kw)
        axes[1].plot(d.hour, d.P_fac/1000, **kw)
        axes[2].plot(d.hour, d.water, **kw)
        axes[3].step(d.hour, d[decision], where='mid', **kw)
    for ax, lab in zip(axes, [ylabel, 'Facility power\n(MW)', 'Water consumed\n(m³/h)', dlabel]):
        ax.set_ylabel(lab); ax.grid(alpha=.25); ax.set_xlim(0, 23)
    axes[0].legend(ncol=5, fontsize=8, frameon=False, loc='upper left', bbox_to_anchor=(0, 1.22))
    axes[3].set_xlabel('Hour of day'); axes[3].set_xticks(range(0, 24, 3))
    fig.suptitle(f'{group}: input (top) and re-optimized result ({note})', fontsize=10)
    fig.savefig(OUT/filename, dpi=170); plt.close(fig)

# 2) electricity price shape: price curves and where the 4 GPU training pauses go
cases = [('Baseline', base, BASE_C), ('Flat', case('Price shape', 'Flat'), '#7f7f7f'),
         ('Peak 6 h earlier', case('Price shape', 'Peak earlier'), '#2166ac'), ('Peak 6 h later', case('Price shape', 'Peak later'), '#b2182b')]
fig, axes = plt.subplots(2, 1, figsize=(8, 5.2), sharex=True, layout='constrained', gridspec_kw=dict(height_ratios=[1.6, 1]))
for k, (name, d, color) in enumerate(cases):
    axes[0].step(d.hour, d.price, where='mid', color=color, lw=2.6 if name == 'Baseline' else 1.5, label=name,
                 ls=['-', ':', '--', '-.'][k], zorder=1 if name == 'Baseline' else 2)
    off = d.hour[d.training == 0].to_numpy()
    axes[1].broken_barh([(h-.45, .9) for h in off], (len(cases)-1-k-.35, .7), color=color)
axes[0].set_ylabel('Electricity price\n($/kWh)'); axes[0].legend(ncol=4, fontsize=8, frameon=False, loc='upper left', bbox_to_anchor=(0, 1.18))
axes[1].set_yticks(range(len(cases))); axes[1].set_yticklabels([c[0] for c in cases][::-1])
axes[1].set_ylabel('GPU training\npaused'); axes[1].set_xlabel('Hour of day'); axes[1].set_xlim(-.5, 23.5); axes[1].set_xticks(range(0, 24, 3))
for ax in axes: ax.grid(alpha=.25)
fig.suptitle('Price shape: the 4 training pauses follow the price peak', fontsize=10)
fig.savefig(OUT/'price_shape.png', dpi=170); plt.close(fig)

# 3) summary: change vs baseline for every case, plus the value of re-scheduling the workload
b0 = T[T.group == 'Baseline'].iloc[0]
R = T[T.group != 'Baseline'].reset_index(drop=True)
labels = [f'{g}: {n}' for g, n in zip(R.group, R.scenario)]
y = np.arange(len(R))
fig, axes = plt.subplots(1, 4, figsize=(12.5, 6.4), sharey=True, layout='constrained')
for ax, col, title, lim in [(axes[0], 'energy_MWh', 'Facility electricity\n(% vs baseline)', 6),
                            (axes[1], 'water_m3', 'Water consumed\n(% vs baseline)', 16),
                            (axes[2], 'common_cost', 'Daily cost: case price + water\n(% vs baseline)', 7)]:
    v = 100*(R[col]/b0[col]-1)
    ax.hlines(y, 0, v.clip(-lim, lim), color='#9aa7b1', lw=1.2); ax.plot(v.clip(-lim, lim), y, 'o', color='#326b85', ms=5)
    for yi, vi in zip(y, v):
        if abs(vi) > lim:
            ax.annotate(f'{vi:+.0f}%', (np.sign(vi)*lim, yi), xytext=(-4*np.sign(vi), 4), textcoords='offset points',
                        ha='right' if vi > 0 else 'left', fontsize=7.5)
    ax.axvline(0, color=BASE_C, lw=.8); ax.set_xlim(-lim*1.08, lim*1.08); ax.set_title(title, fontsize=9.5); ax.grid(axis='x', alpha=.25)
ax = axes[3]; sav = R.rescheduling_saving
ax.barh(y[sav > 0], sav[sav > 0], color='#85b6b1', height=.6)
for yi in y[sav.isna()]:
    ax.text(.012, yi, 'old schedule infeasible', va='center', fontsize=7.5, color='#b2182b')
for yi in y[sav.fillna(1) == 0]:
    ax.text(.012, yi, '0 (same schedule)', va='center', fontsize=7.5)
ax.set_xscale('log'); ax.set_xlim(.01, 2000); ax.set_title('Value of re-scheduling the workload\n($/day, log scale)', fontsize=9.5); ax.grid(axis='x', alpha=.25)
axes[0].set_yticks(y); axes[0].set_yticklabels(labels); axes[0].invert_yaxis()
for k in range(1, len(R)):
    if R.group[k] != R.group[k-1]:
        for a in axes: a.axhline(k-.5, color='#dddddd', lw=.8)
fig.suptitle(f'All cases vs baseline ({b0.energy_MWh:.2f} MWh, {b0.water_m3:.2f} m³, ${b0.cost:,.0f})', fontsize=10)
fig.savefig(OUT/'outcomes.png', dpi=170); plt.close(fig)
