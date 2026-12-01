"""Two inputs at once on P3-W0-C3 (tower-only): inflexible-load level x temperature level; run from bundle root.
`--plot` redraws the figures from the saved CSVs without re-solving."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from robustness_experiments import load

OUT = Path('Reference_sensitivity'); OUT.mkdir(exist_ok=True)
LOADS = [-20, -10, 0, 10, 20]          # % change of CPU web and GPU inference (same timing)
TEMPS = [-7, -3, 0, 3, 7]              # °C added to dry- and wet-bulb (same timing)

if '--plot' not in sys.argv:
    M = load('--tower-only')
    tdb0, twb0, price, web0, inf0 = [np.array(x, copy=True) for x in M['DAYS']['mild']]
    # same settings as reference_sensitivity.py: $13.50/m3 consumed (10 scarcity + 2 withdrawal x 4/3 + 2.5 discharge x 1/3), 12 h batch delay
    M['C_WD'], M['C_DIS'] = 2., 2.5
    M['HX_FORCE'] = None
    M['JOBS']['CPU batch'] = (M['JOBS']['CPU batch'][0], 12)
    M['LO'], M['HI'] = M['bounds']('CPU batch', M['DX'])
    rows, hourly = [], []
    for L in LOADS:
        for dT in TEMPS:
            M['DAYS']['case'] = (tdb0 + dT, twb0 + dT, price, web0*(1+L/100), inf0*(1+L/100))
            db, wb = M['use']('case')
            sol = M['solve'](3, 0, 3, db, wb, cs=10.)
            if sol is None:
                rows.append(dict(load=L, temp=dT, feasible=False)); print(L, dT, 'infeasible', flush=True); continue
            f = M['flows'](*sol, 3, 0, 3, db, wb, cs=10.)
            assert np.all(f['ok']) and np.max(f['P_fac']) <= M['P_DC_MAX'] + 1e-6
            x, g, s = sol
            rows.append(dict(load=L, temp=dT, feasible=True, energy_MWh=f['P_fac'].sum()/1e3, it_MWh=f['P_IT'].sum()/1e3,
                             water_m3=f['V_cons'].sum(), withdrawal_m3=f['V_wd'].sum(),
                             peak_MW=f['P_fac'].max()/1e3, peak_hour=int(np.argmax(f['P_fac'])),
                             peak_withdrawal_m3h=f['V_wd'].max(), peak_withdrawal_hour=int(np.argmax(f['V_wd'])),
                             cost=f['cost'].sum(), hx_hours=int((f['tower_app'] > 0).sum()),
                             training_off=','.join(map(str, np.flatnonzero(g == 0)))))
            hourly.append(pd.DataFrame(dict(load=L, temp=dT, hour=np.arange(24), P_fac=f['P_fac'], V_cons=f['V_cons'],
                                            V_wd=f['V_wd'], batch=x - M['DAYS']['case'][3], training=g)))
            print(L, dT, 'done', flush=True)
    pd.DataFrame(rows).to_csv(OUT/'grid_load_temp.csv', index=False)
    pd.concat(hourly, ignore_index=True).to_csv(OUT/'grid_load_temp_hourly.csv', index=False)

# ---------- figure: 2x2 annotated heatmaps (value + % vs baseline) ----------
G = pd.read_csv(OUT/'grid_load_temp.csv')
plt.rcParams.update({'font.size': 9})
METRICS = [('energy_MWh', 'Total facility electricity (MWh/day)', '{:.1f}'),
           ('water_m3', 'Total water consumed (m³/day)', '{:.1f}'),
           ('peak_MW', 'Peak facility power (MW)', '{:.2f}'),
           ('peak_withdrawal_m3h', 'Peak water withdrawal (m³/h)', '{:.2f}')]
fig, axes = plt.subplots(2, 2, figsize=(10.6, 8.2), layout='constrained')
LIM = max(np.nanmax(np.abs(100*(G[c]/G.loc[(G.load == 0) & (G.temp == 0), c].iloc[0]-1))) for c, _, _ in METRICS)  # one shared color scale
for ax, (col, title, fmt) in zip(axes.flat, METRICS):
    Z = G.pivot(index='load', columns='temp', values=col).loc[LOADS, TEMPS]
    base = Z.loc[0, 0]; P = 100*(Z/base - 1)
    lim = LIM
    im = ax.imshow(P.values, cmap='RdBu_r', norm=TwoSlopeNorm(0, -lim, lim), aspect='auto')
    for i in range(len(LOADS)):
        for j in range(len(TEMPS)):
            v, p = Z.values[i, j], P.values[i, j]
            if np.isnan(v):
                ax.text(j, i, 'infeasible', ha='center', va='center', fontsize=8); continue
            dark = abs(p) > .5*lim
            ax.text(j, i - .12, fmt.format(v), ha='center', va='center', fontsize=9.5,
                    fontweight='bold' if (i, j) == (2, 2) else None, color='white' if dark else '#222222')
            ax.text(j, i + .2, 'baseline' if (i, j) == (2, 2) else f'{p:+.1f}%', ha='center', va='center',
                    fontsize=7.5, color='white' if dark else '#333333')
    ax.set_xticks(range(len(TEMPS))); ax.set_xticklabels([f'{t:+d} °C' if t else '0' for t in TEMPS])
    ax.set_yticks(range(len(LOADS))); ax.set_yticklabels([f'{l:+d}%' if l else '0' for l in LOADS])
    ax.set_xlabel('Temperature offset (dry- and wet-bulb)'); ax.set_ylabel('Inflexible load (CPU web + GPU inference)')
    ax.set_title(title, fontsize=10, loc='left')
    for s in ax.spines.values(): s.set_visible(False)
fig.colorbar(im, ax=axes, shrink=.6, label='Change vs baseline (%), same scale in all panels')
fig.suptitle('P3-W0-C3, load level × temperature level: daily totals and peaks', fontsize=10.5)
fig.savefig(OUT/'grid_load_temp.png', dpi=170); plt.close(fig)

# ---------- figure: is the joint effect additive? (metric vs temperature, one line per load level) ----------
COLORS = ['#2166ac', '#4f9bd1', '#333333', '#e0734f', '#b2182b']
STY = [dict(ls='--', marker='o'), dict(ls=':', marker='v', mfc='white'), dict(ls='-', marker='D', lw=2.4),
       dict(ls=':', marker='^', mfc='white'), dict(ls='--', marker='s')]
fig, axes = plt.subplots(1, 4, figsize=(13, 3.6), layout='constrained')
for ax, (col, title, _) in zip(axes, METRICS):
    for L, c, st in zip(LOADS, COLORS, STY):
        d = G[G.load == L].sort_values('temp')
        kw = dict(lw=1.5, ms=5); kw.update(st)
        ax.plot(d.temp, d[col], color=c, label=f'load {L:+d}%' if L else 'load 0', **kw)
    ax.set_title(title, fontsize=9.5, loc='left'); ax.set_xlabel('Temperature offset (°C)'); ax.set_xticks(TEMPS)
    ax.grid(alpha=.25); ax.spines[['top', 'right']].set_visible(False)
axes[0].legend(fontsize=7.5, frameon=False)
fig.suptitle('Same data as slices: parallel lines = the two effects add; spreading lines = they compound', fontsize=10)
fig.savefig(OUT/'grid_load_temp_slices.png', dpi=170); plt.close(fig)
