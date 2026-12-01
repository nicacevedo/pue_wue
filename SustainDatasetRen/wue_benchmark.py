"""Ren Research modeled ON-SITE WUE weather benchmark (L/kWh-electric).

Use run(path) from a notebook; optional test_city=... holds out that city.
Three tiers within each weather representation:
  U1_constant:  single WUE value
  U2_additive:  WUE = a + b1*weather_1 + b2*weather_2
  U3_piecewise: U2 + hinge(wet-bulb or dry-bulb)

No Q or measured W in Ren data: physical dW/dQ cannot be estimated or
validated. Hour-to-hour scheduling comparisons assume equal electrical demand.
"""
import argparse
import numpy as np
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score

TARGETS = ('ONSITEWUEFIXEDAPPROACH', 'ONSITEWUEFIXEDCOLDWATER')
KEY = ['CITY', 'ZIP', 'TIMESTAMP']
WEATHER = {
    'wetdry': ('WETBULBTEMPERATUREF', 'TEMPERATUREF'),
    'dryrh': ('TEMPERATUREF', 'HUMIDITY'),
}
ENERGY_KWH = 1000.0  # assumed identical electricity use in two hours


def _basis(d, cols, tier, knot):
    weather = [d[c].to_numpy(float) for c in cols]
    if tier == 'U1_constant':
        return np.ones((len(d), 1))
    x = list(weather)
    if tier == 'U3_piecewise':
        x.append(np.maximum(0, weather[0] - knot))
    return np.column_stack(x)


def fit_model(train, target, cols, tier):
    knot = float(train[cols[0]].median())
    m = (DummyRegressor(strategy='mean') if tier == 'U1_constant'
         else Ridge(alpha=1e-5))
    m.fit(_basis(train, cols, tier, knot), train[target])
    def predict(rows):
        return np.maximum(0, m.predict(_basis(rows, cols, tier, knot)))
    # def sensitivity(rows):
    #     # Sensitivity of WUE to +1 in first weather input, second held constant.
    #     low, high = rows.copy(), rows.copy()
    #     low.loc[:, cols[0]] -= .5
    #     high.loc[:, cols[0]] += .5
    #     return predict(high) - predict(low)

    def sensitivity(rows):
        # Convert to float to allow fractional temperature changes
        low, high = rows.copy(), rows.copy()

        col = cols[0]
        low[col] = low[col].astype(float) - 0.5
        high[col] = high[col].astype(float) + 0.5

        return predict(high) - predict(low)
    return predict, sensitivity, knot


def _time_pairs(test, target):
    a = test[KEY + [target, '_pred']].copy()
    b = a.copy()
    b['TIMESTAMP'] = b['TIMESTAMP'] - pd.Timedelta(hours=24)
    return a.merge(b, on=KEY, suffixes=('_now', '_next'))


def evaluate(test, target, predict, sensitivity, cols):
    y = test[target].to_numpy(float)
    p = predict(test)
    tmp = test.copy()
    tmp['_pred'] = p
    worst = (pd.Series(abs(y-p), index=tmp.index)
             .groupby(pd.qcut(tmp[cols[0]], 4, duplicates='drop'),
                      observed=True).mean().max())
    pairs = _time_pairs(tmp, target)
    out = dict(n_test=len(test), WUE_MAE=float(mean_absolute_error(y, p)),
               WUE_R2=float(r2_score(y, p)),
               worst_weather_quartile_MAE=float(worst),
               n_24h_pairs=len(pairs), delta_WUE_MAE=np.nan,
               decision_accuracy=np.nan,
               scheduling_regret_L_per_1000kWh=np.nan,
               dWUE_dfirstweather_median=float(np.median(sensitivity(test))))
    if len(pairs):
        dt = (pairs[f'{target}_next'].to_numpy() -
              pairs[f'{target}_now'].to_numpy())
        dp = (pairs['_pred_next'].to_numpy() -
              pairs['_pred_now'].to_numpy())
        out['delta_WUE_MAE'] = float(np.mean(abs(dt-dp)))
        mask = abs(dt) > .02
        if mask.any():
            out['decision_accuracy'] = float(np.mean((dp[mask] < 0) ==
                                                      (dt[mask] < 0)))
        actual_next = pairs[f'{target}_next'].to_numpy()
        actual_now = pairs[f'{target}_now'].to_numpy()
        choice = np.where(dp < 0, actual_next, actual_now)
        out['scheduling_regret_L_per_1000kWh'] = float(
            ENERGY_KWH * np.mean(choice - np.minimum(actual_now, actual_next)))
    return out


def run(path, test_city=None, weather_sets=('wetdry', 'dryrh')):
    df = pd.read_csv(path, parse_dates=['TIMESTAMP'])
    required = set(KEY + list(TARGETS) +
                   [c for w in weather_sets for c in WEATHER[w]])
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f'Missing expected columns: {sorted(missing)}')
    if 'DATA_AVAILABILITY_WEATHER' in df:
        df = df.loc[df['DATA_AVAILABILITY_WEATHER'] == 1]
    df = (df.dropna(subset=list(required))
          .drop_duplicates(subset=KEY).sort_values('TIMESTAMP').copy())
    if test_city is None:
        times = df.TIMESTAMP.drop_duplicates().sort_values()
        cutoff = times.iloc[int(.75 * len(times))]
        train, test = df.loc[df.TIMESTAMP < cutoff], df.loc[df.TIMESTAMP >= cutoff]
        label = f'future-time holdout: {cutoff}'
    else:
        train, test = df.loc[df.CITY != test_city], df.loc[df.CITY == test_city]
        label = f'unseen city: {test_city}'
    if min(len(train), len(test)) < 20:
        raise ValueError('Need at least 20 rows in each split; check city/date coverage.')
    print(f'{label}; train={len(train)}; test={len(test)}')
    print('MODELED WUE, L/kWh-electric; no measured water, no physical dW/dQ.')
    results = []
    for weather in weather_sets:
        cols = WEATHER[weather]
        for target in TARGETS:
            for tier in ('U1_constant', 'U2_additive', 'U3_piecewise'):
                predict, sensitivity, knot = fit_model(train, target, cols, tier)
                results.append(dict(weather=weather, target=target, model=tier,
                                    knot=knot if tier == 'U3_piecewise' else np.nan,
                                    weather_sensitivity_unit=('per deg F' if weather=='wetdry'
                                                              else 'per deg F'),
                                    **evaluate(test, target, predict, sensitivity, cols)))
    scores = pd.DataFrame(results).set_index(['weather','target','model'])
    with pd.option_context('display.max_columns', None, 'display.width', 250):
        print(scores.round(3).to_string())
    print('\nScheduling regret is an equal-electricity, same-city 24h proxy; no cooling feasibility.')
    return scores


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('file')
    p.add_argument('--test-city', default=None)
    args = p.parse_args()
    run(args.file, test_city=args.test_city)
