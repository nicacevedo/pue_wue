"""Complementary benchmark for MEASURED tower water W and rejected heat Q.

Run: python measured_water_benchmark.py Almeria_WCT_Complete.csv
Requires pandas, numpy, scikit-learn.

Uses a random OOS split because the provided CSV has no campaign/time labels.
For publication-quality cross-experiment validation, provide and split by campaign.
Matched-pair slopes are diagnostics, not identified causal effects.
"""
import sys
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split


def wetbulb_stull(t, rh):
    """Approximate wet-bulb °C from dry-bulb °C and RH%; not a measured value."""
    return (t * np.arctan(.151977 * np.sqrt(rh + 8.313659))
            + np.arctan(t + rh) - np.arctan(rh - 1.676331)
            + .00391838 * rh**1.5 * np.arctan(.023101 * rh) - 4.686035)


def design(d, model, twb_center, tdb_center, knot):
    q = d.Q_kW.to_numpy()
    tw = d.Twb_C.to_numpy() - twb_center
    td = d.Tamb.to_numpy() - tdb_center
    columns = [q]
    if model in ("weather", "piecewise"):
        columns.extend([q * tw, q * td])  # weather-dependent dW/dQ
    if model == "piecewise":
        columns.append(q * np.maximum(0, d.Twb_C.to_numpy() - knot))
    return np.column_stack(columns)


def model_fit(train, tier):
    cw = float(train.Twb_C.median())
    cd = float(train.Tamb.median())
    knot = cw
    m = LinearRegression().fit(design(train, tier, cw, cd, knot), train.q_w_lost)
    def pred(data):
        return m.predict(design(data, tier, cw, cd, knot))
    def marginal(data, step_kw=1.):
        lo, hi = data.copy(), data.copy()
        lo.Q_kW -= step_kw / 2
        hi.Q_kW += step_kw / 2
        return (pred(hi) - pred(lo)) / step_kw  # L/kWh-thermal
    return pred, marginal


def matched_pairs(test, min_dq=15.):
    """Independent-ish empirical contrasts; hold weather, fan, circulation similar."""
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
    # Greedy disjoint pairing so one data point cannot dominate the score.
    chosen, used = [], set()
    for _, i, j in sorted(candidates):
        if i not in used and j not in used:
            chosen.append((i, j))
            used.update([i, j])
    return x, chosen


def run(path):
    d = pd.read_csv(path).drop_duplicates().dropna().reset_index(drop=True)
    required = {'Tin','Tout','Tamb','HR','q','w_fan','q_w_lost'}
    if not required.issubset(d.columns):
        raise ValueError(f"Missing required columns: {sorted(required - set(d.columns))}")
    d['Q_kW'] = 1.163 * d.q * (d.Tin - d.Tout)  # assumes q is m³/h
    d['Twb_C'] = wetbulb_stull(d.Tamb, d.HR)
    d = d.loc[(d.Q_kW > 0) & (d.q_w_lost >= 0)].copy()

    train, test = train_test_split(d, test_size=0.40, random_state=42)
    x, pairs = matched_pairs(test)
    print(f"Measured dataset, train={len(train)}, OOS={len(test)}, disjoint matched pairs={len(pairs)}")
    print('Split is random because experiment identifiers are unavailable. Treat slopes as approximate.')
    summary = []
    for tier in ['constant_slope', 'weather', 'piecewise']:
        pred, slope = model_fit(train, tier)
        p = pred(test)
        sensitivity = slope(test)
        result = {
            'tier': tier,
            'W_MAE_L_h': mean_absolute_error(test.q_w_lost, p),
            'W_R2': r2_score(test.q_w_lost, p),
            'dW_dQ_p10': np.percentile(sensitivity, 10),
            'dW_dQ_median': np.median(sensitivity),
            'dW_dQ_p90': np.percentile(sensitivity, 90),
            'n_pairs': len(pairs),
            'deltaW_MAE_L_h': np.nan,
            'secant_slope_MAE_L_kWh': np.nan,
        }
        if pairs:
            idx0, idx1 = np.array(pairs).T
            observed_dw = (x.q_w_lost.iloc[idx1].to_numpy()
                           - x.q_w_lost.iloc[idx0].to_numpy())
            predicted_dw = pred(x.iloc[idx1]) - pred(x.iloc[idx0])
            dq = x.Q_kW.iloc[idx1].to_numpy() - x.Q_kW.iloc[idx0].to_numpy()
            # Empirical slopes are confounded even after approximate matching.
            result['deltaW_MAE_L_h'] = float(np.mean(abs(observed_dw - predicted_dw)))
            result['secant_slope_MAE_L_kWh'] = float(np.mean(
                abs(observed_dw / dq - predicted_dw / dq)))
        summary.append(result)
    table = pd.DataFrame(summary).set_index('tier')
    with pd.option_context('display.width', 200, 'display.max_columns', None):
        print(table.round(3).to_string())
    print('No cooling-method decision regret is estimable: the rows are not feasible same-duty alternatives.')
    return table


if __name__ == '__main__':
    run(sys.argv[1] if len(sys.argv) > 1 else 'Almeria_WCT_Complete.csv')
