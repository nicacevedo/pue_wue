"""More two-input grids on P3-W0-C3 (tower-only), same baseline as reference_sensitivity.py; run from bundle root.
  python3 reference_grids.py water_temp | cap_load | spread_delay | sweep_load | sweep_temp | sweep_cap | sweep_water
                                                                       (solve one grid -> Reference_sensitivity/grid_<name>.csv)
  python3 reference_grids.py --plot                                    (draw the three figures from the CSVs)
Each cell changes two settings of the baseline day and re-optimizes; every other input stays fixed."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from robustness_experiments import load

OUT = Path('Reference_sensitivity')
BASE = dict(L=0, dT=0, W=13.5, cap=2550., k=1., delay=12)     # baseline settings
GRIDS = {  # name: (row key, row values, column key, column values)
    'water_temp':   ('W', [0, 5, 13.5, 30, 100], 'dT', [-7, -3, 0, 3, 7]),        # water value $/m3 consumed x temperature offset
    'cap_load':     ('L', [-20, -10, 0, 10, 20], 'cap', [2550., 2100., 2050., 2000., 1950.]),  # load % x facility limit kW
    'spread_delay': ('delay', [2, 4, 6, 12, 24], 'k', [0., .5, 1., 1.5]),          # batch max delay h x price spread factor
    # one-input sweeps pushed to the breaking point (second key held at baseline)
    'sweep_load':  ('L', list(range(-50, 51, 10)), 'dT', [0]),
    'sweep_temp':  ('dT', [-7, -5, -3, -1, 0, 1, 3, 5, 7, 9, 11, 13, 15], 'L', [0]),
    'sweep_cap':   ('cap', [2150., 2100., 2050., 2000., 1950., 1900., 1850., 1800.], 'L', [0]),
    'sweep_water': ('W', [0, 2, 5, 10, 13.5, 20, 30, 50, 100, 200], 'dT', [0]),
}

def solve_grid(name):
    rk, rv, ck, cv = GRIDS[name]
    M = load('--tower-only')
    tdb0, twb0, p0, web0, inf0 = [np.array(x, copy=True) for x in M['DAYS']['mild']]
    arrivals = M['JOBS']['CPU batch'][0]
    M['HX_FORCE'] = None
    rows = []
    for r in rv:
        for c in cv:
            S = dict(BASE, **{rk: r, ck: c})
            price = p0.mean() + S['k']*(p0 - p0.mean())               # k scales the spread around the same mean
            M['DAYS']['case'] = (tdb0 + S['dT'], twb0 + S['dT'], price, web0*(1 + S['L']/100), inf0*(1 + S['L']/100))
            db, wb = M['use']('case')
            # water value W $/m3 consumed = scarcity cs + 2 $/m3 withdrawn x 4/3 + 2.5 $/m3 discharged x 1/3 (COC = 4)
            M['C_WD'], M['C_DIS'], cs = (2., 2.5, S['W'] - 3.5) if S['W'] >= 3.5 else (0., 0., S['W'])
            M['P_DC_MAX'] = S['cap']
            M['JOBS']['CPU batch'] = (arrivals, S['delay'])
            M['LO'], M['HI'] = M['bounds']('CPU batch', M['DX'])
            sol = M['solve'](3, 0, 3, db, wb, cs=cs)
            row = {rk: r, ck: c, 'feasible': sol is not None}
            if sol is not None:
                f = M['flows'](*sol, 3, 0, 3, db, wb, cs=cs)
                assert np.all(f['ok']) and np.max(f['P_fac']) <= S['cap'] + 1e-6
                x, g, s = sol
                row.update(energy_MWh=f['P_fac'].sum()/1e3, water_m3=f['V_cons'].sum(), peak_MW=f['P_fac'].max()/1e3,
                           peak_withdrawal_m3h=f['V_wd'].max(), elec_cost=float(np.dot(price, f['P_fac'])),
                           cost_13p5=float(np.dot(price, f['P_fac']) + 13.5*f['V_cons'].sum()),   # common yardstick
                           hx_hours=int((f['tower_app'] > 0).sum()), training_off=','.join(map(str, np.flatnonzero(g == 0))),
                           batch_mean_hour=float(np.dot(np.arange(24), x - web0*(1 + S['L']/100))/(x - web0*(1 + S['L']/100)).sum()))
            rows.append(row); print(name, r, c, 'ok' if sol is not None else 'infeasible', flush=True)
    pd.DataFrame(rows).to_csv(OUT/f'grid_{name}.csv', index=False)



# ---------------------------------------------------------------- figures (python3 reference_grids.py --plot)
def heat(ax, V, text, cmap, norm, xt, yt, xl, yl, title, base=None):
    import matplotlib.pyplot as plt
    V = np.asarray(V, float)
    ax.imshow(np.ma.masked_invalid(V), cmap=cmap, norm=norm, aspect='auto')
    ax.set_facecolor('#e6e6e6')
    for i in range(V.shape[0]):
        for j in range(V.shape[1]):
            if np.isnan(V[i, j]):
                ax.text(j, i, 'infeasible', ha='center', va='center', fontsize=8, color='#444444'); continue
            main, sub = text(i, j)
            rgba = plt.get_cmap(cmap)(norm(V[i, j])); dark = 0.299*rgba[0] + 0.587*rgba[1] + 0.114*rgba[2] < .5
            col = 'white' if dark else '#222222'
            ax.text(j, i - .13, main, ha='center', va='center', fontsize=9.5, color=col, fontweight='bold' if (i, j) == base else None)
            ax.text(j, i + .2, sub, ha='center', va='center', fontsize=7.5, color=col)
    ax.set_xticks(range(len(xt))); ax.set_xticklabels(xt); ax.set_yticks(range(len(yt))); ax.set_yticklabels(yt)
    ax.set_xlabel(xl); ax.set_ylabel(yl); ax.set_title(title, fontsize=10, loc='left')
    for s in ax.spines.values(): s.set_visible(False)

def plot():
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.colors import TwoSlopeNorm, Normalize
    plt.rcParams.update({'font.size': 9})
    TEMP_T = ['−7 °C', '−3 °C', '0', '+3 °C', '+7 °C']
    pct = lambda v, b: f'{100*(v/b - 1):+.1f}%'

    # 1) water value x temperature
    G = pd.read_csv(OUT/'grid_water_temp.csv'); Ws, Ts = GRIDS['water_temp'][1], GRIDS['water_temp'][3]
    piv = lambda c: G.pivot(index='W', columns='dT', values=c).loc[Ws, Ts]
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.9), layout='constrained', gridspec_kw=dict(width_ratios=[1, 1, 1.05]))
    WT = ['$0', '$5', '$13.5 (base)', '$30', '$100']
    for ax, col, title, fmt in [(axes[0], 'water_m3', 'Water consumed (m³/day)', '{:.1f}'),
                                (axes[1], 'peak_withdrawal_m3h', 'Peak water withdrawal (m³/h)', '{:.2f}')]:
        Z = piv(col); b = Z.loc[13.5, 0]; P = 100*(Z/b - 1); lim = np.nanmax(np.abs(P.values))
        heat(ax, P.values, lambda i, j: (fmt.format(Z.values[i, j]), 'baseline' if (i, j) == (2, 2) else pct(Z.values[i, j], b)), 'RdBu_r', TwoSlopeNorm(0, -lim, lim),
             TEMP_T, WT, 'Temperature offset', 'Water value in the objective ($/m³ consumed)', title, base=(2, 2))
    ax = axes[2]
    COLORS = ['#2166ac', '#4f9bd1', '#333333', '#e0734f', '#b2182b']
    STY = [dict(ls='--', marker='o'), dict(ls=':', marker='v', mfc='white'), dict(ls='-', marker='D', lw=2.4),
           dict(ls=':', marker='^', mfc='white'), dict(ls='--', marker='s')]
    for t, c, st, lab in zip(Ts, COLORS, STY, TEMP_T):
        d = G[G.dT == t].set_index('W').loc[Ws]
        kw = dict(lw=1.5, ms=5.5); kw.update(st)
        ax.plot(d.elec_cost - d.elec_cost.iloc[0], d.water_m3.iloc[0] - d.water_m3, color=c, label=lab, **kw)
        if t == 0:
            for w, xx, yy in zip(Ws, d.elec_cost - d.elec_cost.iloc[0], d.water_m3.iloc[0] - d.water_m3):
                ax.annotate(f'${w:g}', (xx, yy), xytext=(6, -10 if w == 5 else 2), textcoords='offset points', fontsize=7.5)
    ax.set_xlabel('Extra electricity cost vs water value \\$0 (\\$/day)'); ax.set_ylabel('Water saved vs water value \\$0 (m³/day)')
    ax.set_title('What pricing water buys, by temperature', fontsize=10, loc='left'); ax.grid(alpha=.25)
    ax.spines[['top', 'right']].set_visible(False); ax.legend(title='Temperature', fontsize=7.5, title_fontsize=8, frameon=False)
    fig.suptitle('Water value × temperature (colors: change vs baseline)', fontsize=10.5)
    fig.savefig(OUT/'grid_water_temp.png', dpi=170); plt.close(fig)

    # 2) facility power limit x load level
    G = pd.read_csv(OUT/'grid_cap_load.csv'); Ls, Cs = GRIDS['cap_load'][1], GRIDS['cap_load'][3]
    piv = lambda c: G.pivot(index='L', columns='cap', values=c).loc[Ls, Cs]
    LT = [f'{l:+d}%' if l else '0' for l in Ls]; CT = ['none\n(2.55 MW)'] + [f'{c/1000:.2f} MW' for c in Cs[1:]]
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8), layout='constrained')
    Z = piv('cost_13p5'); extra = Z.sub(Z[2550.], axis=0); rel = 100*extra.div(Z[2550.], axis=0)
    heat(axes[0], extra.values, lambda i, j: (f'+${extra.values[i, j]:.0f}', f'+{rel.values[i, j]:.2f}%'), 'Oranges',
         Normalize(0, np.nanmax(extra.values)*1.15), CT, LT, 'Facility power limit', 'Inflexible load (CPU web + GPU inference)',
         'Cost of the limit ($/day vs no limit, same load)')
    Z2 = piv('batch_mean_hour')
    heat(axes[1], Z2.values, lambda i, j: (f'{Z2.values[i, j]:.1f} h', f'{Z2.values[i, j] - Z2.values[i, 0]:+.1f} h'), 'Purples_r',
         Normalize(np.nanmin(Z2.values) - 1, np.nanmax(Z2.values) + 1.5), CT, LT, 'Facility power limit', '',
         'How the limit is met: batch runs earlier (mean hour)')
    fig.suptitle(f'Facility power limit × load level (baseline peak {G.loc[(G.L == 0) & (G.cap == 2550.), "peak_MW"].iloc[0]:.2f} MW)', fontsize=10.5)
    fig.savefig(OUT/'grid_cap_load.png', dpi=170); plt.close(fig)

    # 3) price spread x batch flexibility
    G = pd.read_csv(OUT/'grid_spread_delay.csv'); Ds, Ks = GRIDS['spread_delay'][1], GRIDS['spread_delay'][3]
    piv = lambda c: G.pivot(index='delay', columns='k', values=c).loc[Ds, Ks]
    DT = [f'{d} h' + (' (base)' if d == 12 else '') for d in Ds]; KT = ['flat (0×)', '0.5×', '1× (base)', '1.5×']
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), layout='constrained')
    Z = piv('cost_13p5'); val = Z.iloc[0] - Z
    heat(axes[0], val.values, lambda i, j: (f'${val.values[i, j]:.0f}', f'{100*val.values[i, j]/Z.values[0, j]:.1f}%'), 'Greens',
         Normalize(0, val.values.max()*1.15), KT, DT, 'Price spread around the same daily mean', 'Batch maximum delay',
         'Value of batch flexibility ($/day vs 2 h delay)')
    Zp = piv('peak_MW'); b = Zp.loc[12, 1.]; P = 100*(Zp/b - 1); lim = np.abs(P.values).max()
    heat(axes[1], P.values, lambda i, j: (f'{Zp.values[i, j]:.2f}', 'baseline' if (i, j) == (3, 2) else pct(Zp.values[i, j], b)), 'RdBu_r', TwoSlopeNorm(0, -lim, lim),
         KT, DT, 'Price spread around the same daily mean', '', 'Peak facility power (MW)', base=(3, 2))
    fig.suptitle('Price spread × batch flexibility', fontsize=10.5)
    fig.savefig(OUT/'grid_spread_delay.png', dpi=170); plt.close(fig)

    # 4) tornado: how far each input moves each outcome (range over its cases, % vs baseline)
    H = pd.read_csv(OUT/'hourly.csv')
    peaks = H.groupby(['group', 'scenario']).agg(peak_MW=('P_fac', lambda v: v.max()/1e3),
                                                 peak_withdrawal_m3h=('water', lambda v: v.max()*4/3)).reset_index()
    T1 = pd.read_csv(OUT/'totals.csv').merge(peaks, on=['group', 'scenario'])
    T1['cost_13p5'] = T1['common_cost']
    W = pd.read_csv(OUT/'grid_water_temp.csv'); C = pd.read_csv(OUT/'grid_cap_load.csv'); F = pd.read_csv(OUT/'grid_spread_delay.csv')
    b = T1[T1.group == 'Baseline'].iloc[0]
    drivers = [('Temperature ±7 °C', T1[T1.group == 'Temperature level']),
               ('Load ±20%', T1[T1.group == 'Load level']),
               ('Free cooling off', T1[T1.group == 'Cooling control']),
               ('Water value $0–100/m³', W[W.dT == 0]),
               ('Power limit down to 1.95 MW', C[C.L == 0]),
               ('Price shape (flat / ±6 h)', T1[T1.group == 'Price shape']),
               ('Batch delay 2–24 h', F[F.k == 1.]),
               ('Temperature timing ±6 h', T1[T1.group == 'Temperature timing']),
               ('Load timing ±6 h', T1[T1.group == 'Load timing'])]
    mets = [('energy_MWh', 'Electricity'), ('water_m3', 'Water consumed'), ('peak_MW', 'Peak power'),
            ('peak_withdrawal_m3h', 'Peak withdrawal')]
    fig, axes = plt.subplots(1, 4, figsize=(13, 4.2), sharey=True, layout='constrained')
    y = np.arange(len(drivers))
    for ax, (col, title) in zip(axes, mets):
        for k, (name, d) in enumerate(drivers):
            v = 100*(d[col].dropna()/b[col] - 1); lo, hi = min(v.min(), 0), max(v.max(), 0)
            ax.barh(k, hi, color='#c0504d', height=.55); ax.barh(k, lo, color='#2f6fad', height=.55)
            for x, ha, off in [(lo, 'right', -3), (hi, 'left', 3)]:
                if abs(x) >= .05: ax.annotate(f'{x:+.1f}', (x, k), xytext=(off, 0), textcoords='offset points', ha=ha, va='center', fontsize=7)
        ax.axvline(0, color='#333333', lw=.8); ax.set_title(title, fontsize=10); ax.grid(axis='x', alpha=.25)
        ax.set_xlim(-25, 25); ax.set_xlabel('% vs baseline'); ax.spines[['top', 'right']].set_visible(False)
    axes[0].set_yticks(y); axes[0].set_yticklabels([d[0].replace('$', '\\$') for d in drivers]); axes[0].invert_yaxis()
    fig.suptitle('What moves what: range of each outcome when one input changes (blue = down, red = up)', fontsize=10.5)
    fig.savefig(OUT/'what_moves_what.png', dpi=170); plt.close(fig)

    # 5) response curves: each input pushed until it breaks
    if not (OUT/'grid_sweep_load.csv').exists(): return
    b = pd.read_csv(OUT/'grid_sweep_load.csv').query('L == 0').iloc[0]
    MET = [('energy_MWh', 'Electricity', '#2166ac', dict(ls='-', marker='o')),
           ('water_m3', 'Water consumed', '#1b9e77', dict(ls='--', marker='s')),
           ('peak_MW', 'Peak power', '#7570b3', dict(ls=':', marker='^', mfc='white')),
           ('peak_withdrawal_m3h', 'Peak withdrawal', '#d95f02', dict(ls='-.', marker='D', mfc='white')),
           ('cost_13p5', 'Daily cost', '#222222', dict(ls='-', marker='x', lw=1.0))]
    fig, axes = plt.subplots(1, 4, figsize=(15, 4.3), sharey=True, layout='constrained')
    for ax, (name, key, xl, base_x, title) in zip(axes, [
            ('sweep_load', 'L', 'Inflexible load (%)', 0, 'Load: breaks at +40% (CPU limit)'),
            ('sweep_temp', 'dT', 'Temperature offset (°C)', 0, 'Temperature: no break up to +15 °C'),
            ('sweep_cap', 'cap', 'Facility power limit (MW)', None, 'Power limit: breaks at 1.80 MW'),
            ('sweep_water', 'W', 'Water value ($/m³)', 13.5, 'Water value: saturates near $100')]):
        ax.set_title(title.replace('$', '\\$'), fontsize=9.5, loc='left')
        d = pd.read_csv(OUT/f'grid_{name}.csv').sort_values(key)
        x = d[key]/1000 if key == 'cap' else d[key]
        for col, lab, c, st in MET:
            kw = dict(lw=1.6, ms=4.5); kw.update(st)
            ax.plot(x, 100*(d[col]/b[col] - 1), color=c, label=lab, **kw)
        bad = x[~d.feasible]
        if len(bad):
            edge = bad.max() if key == 'cap' else bad.min()
            good = x[d.feasible]; last = good.min() if key == 'cap' else good.max()
            mid = (edge + last)/2
            lo, hi = (x.min() - .02, mid) if key == 'cap' else (mid, x.max() + 2)
            ax.axvspan(lo, hi, color='#dddddd', zorder=0)
            ax.text((lo + hi)/2, 19, 'infeasible', ha='center', fontsize=8, color='#444444', rotation=90, va='top')
        if base_x is not None: ax.axvline(base_x, color='#333333', lw=.8, ls='--')
        else: ax.axvline(b['peak_MW'], color='#333333', lw=.8, ls='--'); ax.invert_xaxis()
        ax.axhline(0, color='#333333', lw=.6); ax.set_xlabel(xl.replace('$', '\\$')); ax.grid(alpha=.25)
        ax.spines[['top', 'right']].set_visible(False)
    axes[0].set_ylabel('% vs baseline'); axes[0].set_ylim(-17, 22); axes[0].legend(fontsize=7.5, frameon=False, loc='lower right')
    fig.suptitle('Response curves: one input at a time, pushed until it breaks (dashed line = baseline; power limit: baseline peak 2.11 MW)', fontsize=10.5)
    fig.savefig(OUT/'response_curves.png', dpi=170); plt.close(fig)


if __name__ == '__main__':
    plot() if sys.argv[1] == '--plot' else solve_grid(sys.argv[1])
