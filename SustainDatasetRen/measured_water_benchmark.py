"""Measured cooling-tower water benchmark (L/h), with thermal duty Q (kW).

W1: W = a + b Q
W2: W1 + additive weather                          (constant dW/dQ)
W3: W2 + Q x centered weather                      (weather-varying dW/dQ)
Thermo: W_evap ~= 3600 Q / h_fg(T_water)            (illustrative; not fitted)

Weather choices:
  wetdry:  estimated wet-bulb + ambient dry-bulb
  dryrh:   ambient dry-bulb + relative humidity
  wetbulb: estimated wet-bulb only

In Almeria, 'Tout' is EXIT WATER temperature, NOT outdoor dry-bulb.
'Tamb' is ambient dry-bulb; 'HR' is relative humidity. Wet-bulb is
estimated from Tamb/HR using Stull; it is not independently measured.

Random held-out rows are a demonstration, not cross-site/campaign validation.
Matched-pair differences are observational diagnostics, not causal effects.
"""
import sys
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split, GroupShuffleSplit

WEATHER = {
    'wetdry': ('Twb_C', 'Tamb'),
    'dryrh': ('Tamb', 'HR'),
    'wetbulb': ('Twb_C',),
}


def wetbulb_stull(t, rh):
    """Approx. °C wet-bulb; generally use with 5-50°C, RH 5-99%."""
    t, rh = np.asarray(t, float), np.asarray(rh, float)
    return (t * np.arctan(.151977 * np.sqrt(rh + 8.313659))
            + np.arctan(t + rh) - np.arctan(rh - 1.676331)
            + .00391838 * rh**1.5 * np.arctan(.023101 * rh) - 4.686035)


def _features(d, tier, cols, centers):
    q = d['Q_kW'].to_numpy(float)
    weather = [d[c].to_numpy(float) - centers[c] for c in cols]
    X = [q]
    if tier in ('W2_additive', 'W3_interactions'):
        X += weather
    if tier == 'W3_interactions':
        X += [q * t for t in weather]
    return np.column_stack(X)


def fit_model(train, tier, cols):
    centers = {c: float(train[c].mean()) for c in cols}
    model = LinearRegression().fit(_features(train, tier, cols, centers),
                                    train['q_w_lost'])
    def predict(rows):
        return model.predict(_features(rows, tier, cols, centers))
    def slope(rows):
        # Exact partial derivative, holding weather fixed, L/h per kW = L/kWh.
        base = np.full(len(rows), float(model.coef_[0]))
        if tier == 'W3_interactions':
            for c, coef in zip(cols, model.coef_[1 + len(cols):]):
                base += coef * (rows[c].to_numpy(float) - centers[c])
        return base
    return predict, slope


def thermo_evap(rows):
    # Q[kW] *3600 [kJ/kWh] / h_fg [kJ/kg] * ~1 L/kg = L/h
    bulk_c = (rows['Tin'].to_numpy(float) + rows['Tout'].to_numpy(float)) / 2
    h_fg_kj_kg = 2500.9 - 2.36 * bulk_c  # approximate latent heat
    p = 3600.0 * rows['Q_kW'].to_numpy(float) / h_fg_kj_kg
    s = 3600.0 / h_fg_kj_kg  # partial derivative at fixed bulk temperature
    return p, s


def matched_pairs(test, min_dq=15.0):
    """Disjoint pairs: different Q, approximately same weather and controls."""
    x = test.reset_index(drop=True)
    candidates = []
    for i in range(len(x)):
        a = x.iloc[i]
        for j in range(i + 1, len(x)):
            b = x.iloc[j]
            dq = abs(a.Q_kW - b.Q_kW)
            dw = abs(a.Twb_C - b.Twb_C)
            dt = abs(a.Tamb - b.Tamb)
            df = abs(a.w_fan - b.w_fan)
            dc = abs(a.q - b.q)
            if dq >= min_dq and dw <= 3 and dt <= 4 and df <= 10 and dc <= 5:
                candidates.append((dw / 3 + dt / 4 + df / 10 + dc / 5, i, j))
    pairs, used = [], set()
    for _, i, j in sorted(candidates):
        if i not in used and j not in used:
            pairs.append((i, j))
            used.update((i, j))
    return x, pairs


def _evaluate(test, x, pairs, predict, slope):
    y = test['q_w_lost'].to_numpy(float)
    p = predict(test)
    s = slope(test)
    quartiles = pd.qcut(test['Twb_C'], q=4, duplicates='drop')
    worst = (pd.Series(abs(y-p), index=test.index)
             .groupby(quartiles, observed=True).mean().max())
    result = dict(n_test=len(test), W_MAE_L_h=mean_absolute_error(y, p),
                  W_R2=r2_score(y, p),
                  worst_weather_MAE_L_h=float(worst),
                  dW_dQ_p10_L_kWh=float(np.percentile(s, 10)),
                  dW_dQ_median_L_kWh=float(np.median(s)),
                  dW_dQ_p90_L_kWh=float(np.percentile(s, 90)),
                  negative_slope_share=float(np.mean(s < 0)),
                  n_pairs=len(pairs), deltaW_MAE_L_h=np.nan,
                  deltaW_sign_accuracy=np.nan,
                  observed_secant_MAE_L_kWh=np.nan)
    if pairs:
        idx_a, idx_b = np.asarray(pairs).T
        obs = (x['q_w_lost'].iloc[idx_b].to_numpy() -
               x['q_w_lost'].iloc[idx_a].to_numpy())
        est = predict(x.iloc[idx_b]) - predict(x.iloc[idx_a])
        dq = (x['Q_kW'].iloc[idx_b].to_numpy() -
              x['Q_kW'].iloc[idx_a].to_numpy())
        result['deltaW_MAE_L_h'] = float(np.mean(abs(obs - est)))
        result['observed_secant_MAE_L_kWh'] = float(np.mean(abs((obs-est)/dq)))
        mask = abs(obs) > 3.0  # ignore ties around measurement noise
        if mask.any():
            result['deltaW_sign_accuracy'] = float(np.mean(
                np.sign(obs[mask]) == np.sign(est[mask])))
    return result


def run(path, weather_sets=('wetdry', 'dryrh', 'wetbulb'),
        include_thermo=True, split_col=None, random_state=42):
    """Return DataFrame indexed by weather input set and model tier."""
    d = pd.read_csv(path).drop_duplicates().reset_index(drop=True)
    required = {'Tin', 'Tout', 'Tamb', 'HR', 'q', 'w_fan', 'q_w_lost'}
    missing = required - set(d.columns)
    if missing:
        raise ValueError(f'Missing columns: {sorted(missing)}')
    d = d.dropna(subset=list(required)).copy()
    # q is assumed m³/h, Q = (rho*cp) q deltaT ≈ 1.163*q*deltaT kW.
    d['Q_kW'] = 1.163 * d['q'] * (d['Tin'] - d['Tout'])
    d['Twb_C'] = wetbulb_stull(d['Tamb'], d['HR'])
    d = d.loc[(d['Q_kW'] > 0) & (d['q_w_lost'] >= 0)].copy()
    unknown = set(weather_sets) - set(WEATHER)
    if unknown:
        raise ValueError(f'Unknown weather set(s): {sorted(unknown)}')
    if split_col is None:
        train, test = train_test_split(d, test_size=.4, random_state=random_state)
        print('Random row split: exploratory only; not cross-campaign validation.')
    else:
        if split_col not in d:
            raise ValueError(f'Missing split column {split_col!r}')
        idx1, idx2 = next(GroupShuffleSplit(test_size=.4, n_splits=1,
                                            random_state=random_state).split(
                                                d, groups=d[split_col]))
        train, test = d.iloc[idx1], d.iloc[idx2]
        print(f'Group-held-out split by {split_col!r}.')
    x, pairs = matched_pairs(test)
    print(f'train={len(train)} test={len(test)} disjoint OOS pairs={len(pairs)}')
    scores = []
    for weather in weather_sets:
        cols = WEATHER[weather]
        for tier in ('W1_heat', 'W2_additive', 'W3_interactions'):
            predict, slope = fit_model(train, tier, cols)
            scores.append(dict(weather=weather, model=tier,
                               **_evaluate(test, x, pairs, predict, slope)))
    if include_thermo:
        scores.append(dict(weather='physical', model='thermo_full_evap',
                           **_evaluate(test, x, pairs,
                                       lambda r: thermo_evap(r)[0],
                                       lambda r: thermo_evap(r)[1])))
    out = pd.DataFrame(scores).set_index(['weather', 'model'])
    with pd.option_context('display.max_columns', None, 'display.width', 230):
        print(out.round(3).to_string())
    print('\nMatched-pair delta/sign scores are observational, NOT actual cooling decisions.')
    print('Thermo baseline assumes all heat rejected through evaporation, no blowdown.')
    print('Twb is approximated from Tamb + HR; Tout is WATER outlet temperature.')
    return out


if __name__ == '__main__':
    run(sys.argv[1] if len(sys.argv) > 1 else 'Almeria_WCT_Complete.csv')
