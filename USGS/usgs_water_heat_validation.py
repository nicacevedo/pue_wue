"""USGS monthly thermoelectric water / heat model comparison.

Put these two files anywhere beneath the current folder:
  cd_env_2008-2020.csv
  monthly_thermoelectric_water_use_estimates_2008-2020.csv

Dependencies: pandas numpy matplotlib scikit-learn
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import mean_absolute_error, r2_score


def find_csv(name):
    paths = sorted(Path('.').rglob(name), key=lambda p: len(p.parts))
    if not paths:
        raise FileNotFoundError(f"Cannot find {name} under {Path.cwd()}")
    print('Reading:', paths[0])
    return pd.read_csv(paths[0], low_memory=False)


# 1. Join monthly modeled consumption to condenser heat and weather.
env = find_csv('cd_env_2008-2020.csv')
water = find_csv('monthly_thermoelectric_water_use_estimates_2008-2020.csv')

# Work only with unambiguous single-tower plant-months.
key = ['Plant.Code', 'YEAR', 'month']
env = env.loc[env['cooling'].eq('tower')].copy()
env = env.loc[~env.duplicated(key, keep=False)]
water = water.loc[water['ModelType'].astype(str).str.lower().eq('tower')].copy()
water = water.rename(columns={'Month': 'month'})
water = water.loc[~water.duplicated(key, keep=False)]

for col in key:
    env[col] = pd.to_numeric(env[col], errors='coerce')
    water[col] = pd.to_numeric(water[col], errors='coerce')

keep = key + ['cu_mgd', 'wd_mgd', 'cu_lower_mgd', 'cu_upper_mgd']
z = env.merge(water[keep], on=key, validate='one_to_one', how='inner')
z['date'] = pd.to_datetime(dict(year=z['YEAR'], month=z['month'], day=1))
z['hours'] = z['date'].dt.days_in_month * 24

# Monthly CD_MMBtu is total monthly energy; cu_mgd is an average daily rate.
z['Q'] = z['CD_MMBtu'] * 293.07107 / z['hours']            # kW
z['W'] = z['cu_mgd'] * 3_785_411.784 / 24                  # L/h
z = z.replace([np.inf, -np.inf], np.nan)
z = z.dropna(subset=['Q', 'W', 'DB_C', 'WB_C', 'Plant.Code', 'YEAR'])
z = z[(z.Q > 0) & (z.W >= 0)].copy().reset_index(drop=True)

# Approximate RH inferred from dry- and wet-bulb measurements, assuming 101.325 kPa.
def p_sat(T):
    return 0.61094 * np.exp(17.625 * T / (243.04 + T))  # kPa

e = p_sat(z.WB_C) - 0.00066 * (1 + 0.00115*z.WB_C) * 101.325 * (z.DB_C-z.WB_C)
z['RH_est'] = np.clip(100 * e / p_sat(z.DB_C), 0, 100)

print(f"Joined: {len(z):,} plant-months, {z['Plant.Code'].nunique():,} plants")
print('Cooling type: tower | Target: USGS *modeled* water consumption')

# 2. Model progression: physical, additive, interactions, and piecewise weather.
models = {
    'M1: Q': ['Q'],
    'M2: Q + DB': ['Q', 'DB_C'],
    'M2: Q + WB': ['Q', 'WB_C'],
    'M2: Q + DB + WB': ['Q', 'DB_C', 'WB_C'],
    'M2: Q + DB + RH': ['Q', 'DB_C', 'RH_est'],
    'M3: Q × DB': ['Q', 'DB_C', 'WB_C', 'QxDB'],
    'M3: Q × WB': ['Q', 'DB_C', 'WB_C', 'QxWB'],
    'M3: Q × DB + Q × WB': ['Q', 'DB_C', 'WB_C', 'QxDB', 'QxWB'],
    'M3: Q × DB + Q × RH': ['Q', 'DB_C', 'RH_est', 'QxDB', 'QxRH'],
    'M4: Piecewise WB': ['Q', 'WB_C', 'Hot', 'QxHot'],
    'M4: Q² + weather': ['Q', 'DB_C', 'WB_C', 'Q2'],
}

# 3. Genuine plant holdout plus a separate future-year test.
train_idx, test_idx = next(GroupShuffleSplit(
    n_splits=1, test_size=0.25, random_state=42
).split(z, groups=z['Plant.Code']))
experiments = {
    'Unseen plants': (z.iloc[train_idx].copy(), z.iloc[test_idx].copy()),
    'Future years (2018–20)': (z.loc[z.YEAR <= 2017].copy(),
                               z.loc[z.YEAR >= 2018].copy())
}

rows, slope_rows = [], []
fig, axes = plt.subplots(2, 3, figsize=(17, 10))
shown = ['Thermo: constant', 'Thermo: hfg(WB)', 'M1: Q',
         'M2: Q + DB + WB', 'M3: Q × DB + Q × WB', 'M3: Q × DB + Q × RH']
colors = dict(zip(shown, plt.cm.tab10.colors))

for row, (label, (tr, te)) in enumerate(experiments.items()):
    centers = tr[['Q', 'DB_C', 'WB_C', 'RH_est']].mean()
    wb_cut = tr.WB_C.median()

    for part in (tr, te):
        part['QxDB'] = part.Q * (part.DB_C - centers.DB_C)
        part['QxWB'] = part.Q * (part.WB_C - centers.WB_C)
        part['QxRH'] = part.Q * (part.RH_est - centers.RH_est)
        part['Hot'] = (part.WB_C >= wb_cut).astype(float)
        part['QxHot'] = part.Q * part.Hot
        part['Q2'] = part.Q * (part.Q - centers.Q)

    Q = te.Q.to_numpy()
    W = te.W.to_numpy()
    preds = {
        'Thermo: constant': Q * 3600 / 2450,
        'Thermo: hfg(WB)': Q * 3600 / (2501 - 2.361 * te.WB_C.to_numpy())
    }
    deriv = {
        'Thermo: constant': np.full(len(te), 3600/2450),
        'Thermo: hfg(WB)': 3600 / (2501 - 2.361*te.WB_C.to_numpy())
    }

    for name, features in models.items():
        fit = LinearRegression().fit(tr[features], tr.W)
        b = dict(zip(features, fit.coef_))
        preds[name] = fit.predict(te[features])
        slope = np.full(len(te), b['Q'])
        for term, col in [('QxDB','DB_C'), ('QxWB','WB_C'), ('QxRH','RH_est')]:
            if term in b:
                slope += b[term] * (te[col].to_numpy()-centers[col])
        if 'QxHot' in b:
            slope += b['QxHot'] * te.Hot.to_numpy()
        if 'Q2' in b:
            slope += b['Q2'] * (2*Q-centers.Q)
        deriv[name] = slope

    for name, pred in preds.items():
        slope = deriv[name]
        rows.append({
            'Test': label, 'Model': name, 'N': len(te),
            'R2': r2_score(W, pred),
            'MAE_L_h': mean_absolute_error(W, pred),
            'WAPE_%': 100*np.abs(pred-W).sum()/W.sum(),
            'Bias_L_h': np.mean(pred-W),
            'Neg_pred_%': 100*np.mean(pred < 0),
            'Neg_slope_%': 100*np.mean(slope < 0),
            'dW_dQ_med': np.median(slope)
        })
        slope_rows.append({'Test':label, 'Model':name,
                           'p05':np.percentile(slope,5),
                           'p50':np.median(slope),
                           'p95':np.percentile(slope,95)})

    # Same observations in all three diagnostics; sampling changes plots only.
    sample = np.random.default_rng(42).choice(
        len(te), min(len(te), 1200), replace=False
    )
    ax = axes[row,0]
    ax.scatter(Q[sample]/1000, W[sample]/1000, s=8, c='black',
               alpha=.35, label='USGS estimated W')
    for name in shown:
        p = preds[name][sample]
        good = p > 0
        ax.scatter(Q[sample][good]/1000, p[good]/1000,
                   s=7, alpha=.26, label=name, color=colors[name])
    ax.set(xscale='log', yscale='log', xlabel='Heat rejected (MW)',
           ylabel='Consumption (thousand L/h)', title=label+' — W vs Q')

    ax = axes[row,1]
    ax.scatter(te.WB_C.to_numpy()[sample], (W/Q)[sample],
               c='black', marker='x', alpha=.22, s=13,
               label='Observed W/Q (not derivative)')
    for name in shown:
        ax.scatter(te.WB_C.to_numpy()[sample], deriv[name][sample],
                   s=9, alpha=.32, color=colors[name], label=name)
    ax.axhline(0, color='gray', lw=.8)
    ax.set(xlabel='Wet-bulb temperature (°C)', ylabel='dW/dQ (L/kWh)',
           title=label+' — model marginal slopes')

    ax = axes[row,2]
    for name in ['M1: Q', 'M2: Q + DB + WB', 'M3: Q × DB + Q × WB']:
        ax.scatter(te.WB_C.to_numpy()[sample], (preds[name]-W)[sample]/1000,
                   s=9, alpha=.35, label=name)
    ax.axhline(0, color='black', ls='--', lw=1)
    ax.set(xlabel='Wet-bulb temperature (°C)',
           ylabel='Prediction − USGS estimate (thousand L/h)',
           title=label+' — residual vs weather')

for ax in axes.flat:
    ax.grid(alpha=.2)
    ax.legend(fontsize=7, ncol=2)
plt.tight_layout()
plt.show()

metrics = pd.DataFrame(rows)
print('\nOOS model comparison (lower WAPE is better):')
print(metrics.sort_values(['Test', 'WAPE_%']).round(3).to_string(index=False))
print('\nMarginal slope stability (L/kWh):')
print(pd.DataFrame(slope_rows).round(3).to_string(index=False))
metrics.to_csv('usgs_oos_model_metrics.csv', index=False)
