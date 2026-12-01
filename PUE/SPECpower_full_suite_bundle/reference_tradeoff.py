"""Electricity-water trade-off curves on P3-W0-C3 (tower-only), one curve per input scenario; run from bundle root.
  python3 reference_tradeoff.py load | temp | price     (solve one group -> Reference_sensitivity/tradeoff_<group>.csv)
  python3 reference_tradeoff.py --plot                  (draw tradeoff_curves.png from the CSVs)
Each curve sweeps the water value ($/m3 consumed) and re-optimizes everything (batch, GPU training, free cooling)."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

OUT = Path('Reference_sensitivity')
WATER = [0, 2, 5, 10, 13.5, 20, 30, 50, 100, 200]          # water value, $/m3 consumed (13.5 = baseline)
GROUPS = {  # group: list of (label, load %, temperature offset °C, price transform)
    'load':  [(f'{L:+d}%' if L else 'baseline', L, 0, 'base') for L in [-20, -10, 0, 10, 20]],
    'temp':  [(f'{T:+d} °C' if T else 'baseline', 0, T, 'base') for T in [-7, -3, 0, 3, 7]],
    'price': [('baseline', 0, 0, 'base'), ('flat', 0, 0, 'flat'), ('peak 6 h earlier', 0, 0, 'early'), ('peak 6 h later', 0, 0, 'late')],
}

def solve_group(group):
    from robustness_experiments import load
    M = load('--tower-only')
    tdb0, twb0, p0, web0, inf0 = [np.array(x, copy=True) for x in M['DAYS']['mild']]
    PRICE = dict(base=p0, flat=np.full(24, p0.mean()), early=np.roll(p0, -6), late=np.roll(p0, 6))
    M['HX_FORCE'] = None
    M['JOBS']['CPU batch'] = (M['JOBS']['CPU batch'][0], 12)
    M['LO'], M['HI'] = M['bounds']('CPU batch', M['DX'])
    rows = []
    for label, L, T, pk in GROUPS[group]:
        price = PRICE[pk]
        M['DAYS']['case'] = (tdb0 + T, twb0 + T, price, web0*(1 + L/100), inf0*(1 + L/100))
        db, wb = M['use']('case')
        for W in WATER:
            # same split as reference_grids.py: scarcity + 2 $/m3 withdrawn x 4/3 + 2.5 $/m3 discharged x 1/3 (COC = 4)
            M['C_WD'], M['C_DIS'], cs = (2., 2.5, W - 3.5) if W >= 3.5 else (0., 0., W)
            sol = M['solve'](3, 0, 3, db, wb, cs=cs)
            row = dict(group=group, scenario=label, W=W, feasible=sol is not None)
            if sol is not None:
                f = M['flows'](*sol, 3, 0, 3, db, wb, cs=cs)
                assert np.all(f['ok']) and np.max(f['P_fac']) <= M['P_DC_MAX'] + 1e-6
                x, g, s = sol
                row.update(energy_MWh=f['P_fac'].sum()/1e3, water_m3=f['V_cons'].sum(), elec_cost=float(np.dot(price, f['P_fac'])),
                           hx_hours=int((f['tower_app'] > 0).sum()), training_off=','.join(map(str, np.flatnonzero(g == 0))))
            rows.append(row); print(group, label, W, 'ok' if sol is not None else 'infeasible', flush=True)
    pd.DataFrame(rows).to_csv(OUT/f'tradeoff_{group}.csv', index=False)

def plot():
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size': 9})
    DIV = ['#2166ac', '#4f9bd1', '#333333', '#e0734f', '#b2182b']
    STY5 = [dict(ls='--', marker='o'), dict(ls=':', marker='v', mfc='white'), dict(ls='-', marker='D', lw=2.4),
            dict(ls=':', marker='^', mfc='white'), dict(ls='--', marker='s')]
    PAL = dict(load=(DIV, STY5), temp=(DIV, STY5),
               price=(['#333333', '#7b3294', '#1b9e77', '#d95f02'],
                      [STY5[2], dict(ls='--', marker='o'), dict(ls=':', marker='^', mfc='white'), dict(ls='-.', marker='s')]))
    TITLE = dict(load='Inflexible load level', temp='Temperature level', price='Price shape')
    fig, axes = plt.subplots(2, 3, figsize=(13, 8), layout='constrained')
    for j, group in enumerate(GROUPS):
        D = pd.read_csv(OUT/f'tradeoff_{group}.csv'); D = D[D.feasible]
        cols, stys = PAL[group]
        for (label, *_), c, st in zip(GROUPS[group], cols, stys):
            d = D[D.scenario == label].sort_values('W')
            kw = dict(lw=1.5, ms=5, color=c); kw.update(st)
            for i, (xcol, ycol) in enumerate([('water_m3', 'energy_MWh'), ('dW', 'dC')]):
                if i == 1:   # relative to the curve's own $0 point: m3 saved and extra electricity cost
                    d = d.assign(dW=d.water_m3.iloc[0] - d.water_m3, dC=d.elec_cost - d.elec_cost.iloc[0])
                ax = axes[i, j]
                ax.plot(d[xcol], d[ycol], label=label, **kw)
                b = d[d.W == 13.5]
                ax.plot(b[xcol], b[ycol], ls='none', marker='*', ms=13, color=c, mec='white', mew=.8, zorder=5)
        for i in range(2):
            axes[i, j].grid(alpha=.25); axes[i, j].spines[['top', 'right']].set_visible(False)
        axes[0, j].set_title(TITLE[group], fontsize=10, loc='left')
        axes[0, j].set_xlabel('Water consumed (m³/day)'); axes[0, j].set_ylabel('Facility electricity (MWh/day)')
        axes[1, j].set_xlabel('Water saved vs own \\$0 point (m³/day)'); axes[1, j].set_ylabel('Extra electricity cost vs own \\$0 point (\\$/day)')
        axes[0, j].legend(fontsize=7.5, frameon=False)
    # label the water value along the baseline curve (top-left panel)
    d = pd.read_csv(OUT/'tradeoff_load.csv'); d = d[(d.scenario == 'baseline') & d.feasible]
    for _, r in d[d.W.isin([0, 13.5, 100])].iterrows():
        axes[0, 0].annotate(f'\\${r.W:g}', (r.water_m3, r.energy_MWh), xytext=(-4, 7), textcoords='offset points', fontsize=7.5, color='#333333')
    for j in range(3): axes[1, j].set_xlim(-.1, 2.6); axes[1, j].set_ylim(-4, 140)
    fig.suptitle('Electricity–water trade-off: each curve sweeps the water value \\$0→\\$200/m³ and re-optimizes everything '
                 '(★ = \\$13.50 baseline)', fontsize=10.5)
    fig.savefig(OUT/'tradeoff_curves.png', dpi=170); plt.close(fig)

if __name__ == '__main__':
    plot() if sys.argv[1] == '--plot' else solve_group(sys.argv[1])
