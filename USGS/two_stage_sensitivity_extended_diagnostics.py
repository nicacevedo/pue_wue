# ===== TWO-STAGE M3: PREDICTION, DECOMPOSITION & DIAGNOSTICS =====
# Append after the original experiments / plot_data cells.
# Outdoor T ~ Q estimates associations, NOT causal temperature responses.
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, mean_absolute_error
from IPython.display import display

BASE = ['M1: Q', 'M2: Q + DB + WB', 'M3: Q × DB + Q × WB']

def temp_X(d):
    x = pd.DataFrame({'Q_MW': d.Q / 1000}, index=d.index)
    for m in range(2, 13):
        x[f'month_{m}'] = (d.month == m).astype(int)
    return x

def water_X(d, db, wb, db0, wb0):
    q = d.Q.to_numpy()
    return pd.DataFrame({'Q': q, 'DB_C': db, 'WB_C': wb,
                         'QxDB': q * (db - db0), 'QxWB': q * (wb - wb0)},
                        index=d.index)

def rmse(y, p):
    return np.sqrt(np.mean((np.asarray(p) - np.asarray(y))**2))

def water_score(y, p, plants, q, wb):
    e = np.asarray(p) - np.asarray(y)
    t = pd.DataFrame({'plant': np.asarray(plants), 'W': y, 'AE': abs(e)})
    g = t.groupby('plant').agg(n=('W', 'size'), W=('W', 'sum'), AE=('AE', 'sum'))
    g = g[(g.n >= 6) & (g.W > 0)]
    return {'R2': r2_score(y, p), 'MAE_L_h': np.mean(abs(e)),
            'RMSE_L_h': rmse(y, p), 'WAPE_%': 100 * abs(e).sum() / y.sum(),
            'Bias_L_h': np.mean(e), 'Bias_%': 100 * e.sum() / y.sum(), 'P90_AE_L_h': np.percentile(abs(e), 90),
            'Neg_pred_%': 100 * (np.asarray(p) < 0).mean(),
            'Plant_med_WAPE_%': (100 * g.AE / g.W).median() if len(g) else np.nan,
            'Plant_P90_WAPE_%': (100 * g.AE / g.W).quantile(.9) if len(g) else np.nan,
            'Err_corr_Q': np.corrcoef(e, q)[0, 1] if np.std(e) > 0 else np.nan,
            'Err_corr_WB': np.corrcoef(e, wb)[0, 1] if np.std(e) > 0 else np.nan}

stage_rows, water_rows, slope_rows, bin_rows, check_rows = [], [], [], [], []
fig, axes = plt.subplots(len(experiments), 4,
                         figsize=(21, 4.7 * len(experiments)), squeeze=False)

for row, (label, (tr, _)) in enumerate(experiments.items()):
    te = plot_data[label]['te']  # EXACT held-out rows as the original models
    q, y = te.Q.to_numpy(), te.W.to_numpy()
    db, wb = te.DB_C.to_numpy(), te.WB_C.to_numpy()
    qtr = tr.Q.to_numpy()
    xtr, xte = temp_X(tr), temp_X(te)

    # Stage A: Q + month -> outdoor DB / WB (compare against month-only).
    tfits, th = {}, {}
    for col, actual in [('DB_C', db), ('WB_C', wb)]:
        tfits[col] = LinearRegression().fit(xtr, tr[col])
        th[col] = tfits[col].predict(xte)
        month_only = LinearRegression().fit(xtr.drop(columns='Q_MW'), tr[col])
        p0 = month_only.predict(xte.drop(columns='Q_MW'))
        test_slope = LinearRegression().fit(xte, te[col]).coef_[0]
        stage_rows.append({'Test': label, 'T': col,
            'dT/dQ_train_°C/MW': tfits[col].coef_[0],
            'dT/dQ_test_°C/MW': test_slope,
            'R2': r2_score(actual, th[col]), 'R2_month_only': r2_score(actual, p0),
            'RMSE_°C': rmse(actual, th[col]), 'RMSE_month_only_°C': rmse(actual, p0),
            'Bias_°C': np.mean(th[col] - actual)})
    db_hat, wb_hat = th['DB_C'], th['WB_C']
    a_db, a_wb = (tfits[c].coef_[0] / 1000 for c in ['DB_C', 'WB_C'])  # °C/kW

    # Stage B: original M3 on observed TRAINING weather, then substitute fitted T.
    db0, wb0 = tr.DB_C.mean(), tr.WB_C.mean()
    fit_w = LinearRegression().fit(
        water_X(tr, tr.DB_C.to_numpy(), tr.WB_C.to_numpy(), db0, wb0), tr.W)
    b = dict(zip(['Q', 'DB_C', 'WB_C', 'QxDB', 'QxWB'], fit_w.coef_))
    pred2 = fit_w.predict(water_X(te, db_hat, wb_hat, db0, wb0))
    preds = {name: np.asarray(plot_data[label]['preds'][name]) for name in BASE}
    preds['Two-stage M3'] = pred2
    for name, p in preds.items():
        water_rows.append({'Test': label, 'Model': name,
                           **water_score(y, p, te['Plant.Code'], q, wb)})

    # Analytical sensitivities (L/kWh = (L/h)/kW).
    original = plot_data[label]['deriv']
    direct = np.asarray(original[BASE[2]])  # at OBSERVED weather
    ind_db = (b['DB_C'] + b['QxDB'] * q) * a_db
    ind_wb = (b['WB_C'] + b['QxWB'] * q) * a_wb
    indirect = ind_db + ind_wb
    path_observed = direct + indirect       # path anchored at observed T
    direct_fitted = (b['Q'] + b['QxDB'] * (db_hat - db0) +
                     b['QxWB'] * (wb_hat - wb0))
    path_fitted = direct_fitted + indirect   # TRUE derivative of composed model
    slopes = {name: np.asarray(original[name]) for name in BASE}
    slopes.update({'Indirect DB path': ind_db, 'Indirect WB path': ind_wb,
                   'Indirect T path': indirect, 'M3 path (observed T)': path_observed,
                   'Two-stage path (fitted T)': path_fitted})
    for name, s in slopes.items():
        slope_rows.append({'Test': label, 'Sensitivity': name,
            'P05_L/kWh': np.percentile(s, 5), 'Median_L/kWh': np.median(s),
            'P95_L/kWh': np.percentile(s, 95), 'Negative_%': 100 * (s < 0).mean()})

    # A numerical finite-difference audit verifies the composed-model derivative.
    sub = te.iloc[:min(40, len(te))].copy()
    def composed(d):
        xt = temp_X(d)
        return fit_w.predict(water_X(d, tfits['DB_C'].predict(xt),
                                      tfits['WB_C'].predict(xt), db0, wb0))
    plus, minus = sub.copy(), sub.copy()
    plus['Q'] += 1.0; minus['Q'] -= 1.0  # central difference, 1 kW
    numeric = (composed(plus) - composed(minus)) / 2.0
    checks = {'Test': label,
        'Test_Q_outside_train_range_%': 100 * ((q < qtr.min()) | (q > qtr.max())).mean(),
        'Predicted_WB_above_DB_%': 100 * (wb_hat > db_hat).mean(),
        'Median_|indirect/direct|_%': 100 * np.median(abs(indirect) / np.maximum(abs(direct), 1e-8)),
        'Path_sign_flip_%': 100 * np.mean((direct * path_observed) < 0),
        'Corr_DB_WB_train': tr[['DB_C', 'WB_C']].corr().iloc[0, 1],
        'Finite_diff_max_error_L/kWh': np.max(abs(numeric - path_fitted[:len(sub)])),
        'Two_stage_minus_M3_WAPE_pp': (
            100 * np.abs(pred2 - y).sum() / y.sum() -
            100 * np.abs(preds[BASE[2]] - y).sum() / y.sum())}
    check_rows.append(checks)

    # Held-out descriptive references: within each WB decile, W ~ Q + DB.
    bins = pd.qcut(te.WB_C, 10, labels=False, duplicates='drop').to_numpy()
    xplot, ratio, empirical = [], [], []
    binned = {name: [] for name in slopes}
    for k in np.unique(bins):
        ix = bins == k
        fit_bin = LinearRegression().fit(te.loc[ix, ['Q', 'DB_C']], y[ix])
        wb_med = np.median(wb[ix])
        qiqr = np.percentile(q[ix], 75) - np.percentile(q[ix], 25)
        xplot.append(wb_med)
        ratio.append(np.median(y[ix] / q[ix]))  # a RATIO, not a derivative
        empirical.append(fit_bin.coef_[0])     # observational bin slope
        for name, s in slopes.items():
            binned[name].append(np.median(s[ix]))
        bin_rows.append({'Test': label, 'WB_bin': int(k) + 1, 'N': ix.sum(),
            'WB_median_°C': wb_med, 'Q_IQR_kW': qiqr,
            'Empirical_slope_L/kWh': fit_bin.coef_[0],
            'Empirical_R2': fit_bin.score(te.loc[ix, ['Q', 'DB_C']], y[ix]),
            'USGS_W/Q_L/kWh': ratio[-1],
            'M3_partial_L/kWh': binned[BASE[2]][-1],
            'Two_stage_total_L/kWh': binned['Two-stage path (fitted T)'][-1]})

    # Plot 1: temperature prediction, actual observations are the 1:1 reference.
    ax = axes[row, 0]
    for col, actual in [('DB_C', db), ('WB_C', wb)]:
        ax.scatter(actual, th[col], s=6, alpha=.13,
                   label=f'{col} (R²={r2_score(actual, th[col]):.2f})')
    lim = [min(db.min(), wb.min(), db_hat.min(), wb_hat.min()),
           max(db.max(), wb.max(), db_hat.max(), wb_hat.max())]
    ax.plot(lim, lim, 'k--', lw=1, label='1:1 reference')
    ax.set(xlabel='USGS weather (°C)', ylabel='Predicted T (°C)',
           title=f'{label}: Stage A weather')
    ax.legend(fontsize=7)

    # Plot 2: reference water vs each original / two-stage model.
    ax = axes[row, 1]
    sample = np.random.default_rng(42).choice(len(te), min(len(te), 1000), replace=False)
    for name, p in preds.items():
        wape = 100 * np.abs(p - y).sum() / y.sum()
        ax.scatter(y[sample] / 1000, p[sample] / 1000,
                   s=7, alpha=.20, label=f'{name} ({wape:.1f}% WAPE)')
    ax.axline((0, 0), slope=1, color='black', ls='--', lw=1)
    ax.set(xlabel='USGS W (thousand L/h)', ylabel='Predicted W (thousand L/h)',
           title='OOS water: 1:1 reference')
    ax.legend(fontsize=7)

    # Plot 3: signed percentage bias vs WB climate (0 = unbiased).
    ax = axes[row, 2]
    for name, p in preds.items():
        err = [100 * (p[bins == k] - y[bins == k]).sum() / y[bins == k].sum()
               for k in np.unique(bins)]
        ax.plot(xplot, err, 'o-', ms=3, label=name)
    ax.axhline(0, color='black', ls='--', lw=1)
    ax.set(xlabel='WB decile median (°C)', ylabel='Signed bias (%)',
           title='Residual bias by wet-bulb')
    ax.legend(fontsize=7)

    # Plot 4: original marginal slopes, indirect term and full composed slope.
    ax = axes[row, 3]
    ax.plot(xplot, ratio, 'x--', color='gray', label='USGS W/Q (NOT slope)')
    ax.plot(xplot, empirical, 'k^:', ms=5, label='Empirical test-bin W~Q+DB')
    for name in BASE + ['Indirect T path', 'Two-stage path (fitted T)']:
        ax.plot(xplot, binned[name], 'o-', ms=3, label=name)
    ax.axhline(0, color='gray', lw=.7)
    ax.set(xlabel='WB decile median (°C)', ylabel='L/kWh',
           title='Sensitivity: conditional vs total path')
    ax.legend(fontsize=7, ncol=1)

for ax in axes.flat:
    ax.grid(alpha=.2)
plt.tight_layout()
plt.show()

print('1. WEATHER MODEL: Q + month vs month-only baseline (held-out)')
display(pd.DataFrame(stage_rows).round(3))
print('2. WATER MODEL: OOS accuracy, plant-level errors and residual correlations')
display(pd.DataFrame(water_rows).round(3))
print('3. SENSITIVITY: conditional, indirect and composed paths (L/kWh)')
display(pd.DataFrame(slope_rows).round(4))
print('4. EMPIRICAL WB-BIN REFERENCES (descriptive, not causal)')
display(pd.DataFrame(bin_rows).round(3))
print('5. SANITY CHECKS (weather physics, extrapolation, finite differences)')
display(pd.DataFrame(check_rows).round(4))
print('Interpretation: USGS W is a modeled reference, W/Q is not dW/dQ; '
      'empirical bin slopes and outdoor dT/dQ are associations, not causal effects.')
