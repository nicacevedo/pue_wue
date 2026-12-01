"""Benchmark three transferable WUE surrogate models on the Ren Research dataset.

Run:
    python wue_benchmark.py '/path/to/hourly_data.csv'
    python wue_benchmark.py '/path/to/hourly_data.csv' --test-city Austin

Requires pandas, numpy, scikit-learn.

IMPORTANT: This dataset contains MODELED on-site WUE in L/kWh of ELECTRICITY,
not measured water or rejected thermal power Q. This script does not validate
physical dW/dQ or the real feasibility/energy cost of changing cooling methods.
"""
import argparse
import numpy as np
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score

ON_SITE = ["ONSITEWUEFIXEDAPPROACH", "ONSITEWUEFIXEDCOLDWATER"]
TWB, TDB = "WETBULBTEMPERATUREF", "TEMPERATUREF"
KEY = ["CITY", "ZIP", "TIMESTAMP"]
ENERGY_KWH = 1000.0  # illustrative, FIXED electricity demand for scheduling


def basis(data, level, knot=None, allow_jump=False):
    """All transforms use weather available for the evaluated row."""
    twb = data[TWB].to_numpy(dtype=float)
    tdb = data[TDB].to_numpy(dtype=float)
    if level == "constant":
        return np.ones((len(data), 1))
    x = [twb, tdb]
    if level == "piecewise":
        x.append(np.maximum(0, twb - knot))       # changes wet-bulb slope
        if allow_jump:
            x.append((twb > knot).astype(float))  # modeled mode switch
    return np.column_stack(x)


def choose_knot(train, target):
    """Training-only choice. A jump is used only when the target has zeros."""
    wet = train[TWB]
    zero = train[target].eq(0)
    nonzero = train[target].gt(0)
    # Only use a zero/nonzero breakpoint if those classes separate by wet bulb.
    if (zero.sum() >= max(3, int(0.02 * len(train))) and nonzero.any()
            and wet[zero].max() < wet[nonzero].min()):
        return float((wet[zero].max() + wet[nonzero].min()) / 2), True
    return float(wet.median()), False


def fit_level(train, target, level):
    knot, jump = choose_knot(train, target)
    if level != "piecewise":
        jump = False
    model = (DummyRegressor(strategy="mean") if level == "constant"
             else Ridge(alpha=1e-5))
    model.fit(basis(train, level, knot, jump), train[target])

    def predict(rows):
        return np.maximum(0, model.predict(basis(rows, level, knot, jump)))

    return predict, knot, jump


def next_day_pairs(test, target, pred_col):
    """Same-city, same-clock-hour alternatives exactly 24 hours apart."""
    a = test[KEY + [target, pred_col]].copy()
    b = a.copy()
    b["TIMESTAMP"] = b["TIMESTAMP"] - pd.Timedelta(hours=24)
    return a.merge(b, on=KEY, suffixes=("_now", "_next"), how="inner")


def evaluate(test, target, pred_col, predict):
    y = test[target].to_numpy()
    p = test[pred_col].to_numpy()
    wet_bin = pd.qcut(test[TWB], q=4, duplicates="drop")
    worst_regime = (pd.Series(abs(y - p), index=test.index)
                    .groupby(wet_bin, observed=True).mean().max())

    pairs = next_day_pairs(test, target, pred_col)
    delta_mae = np.nan
    regret_l = np.nan
    decision_accuracy = np.nan
    n_decisions = 0
    if len(pairs):
        delta_true = pairs[f"{target}_next"] - pairs[f"{target}_now"]
        delta_pred = pairs[f"{pred_col}_next"] - pairs[f"{pred_col}_now"]
        delta_mae = float(np.mean(abs(delta_true - delta_pred)))

        choose_next = delta_pred.to_numpy() < 0
        actual_next = pairs[f"{target}_next"].to_numpy()
        actual_now = pairs[f"{target}_now"].to_numpy()
        chosen = np.where(choose_next, actual_next, actual_now)
        regret_l = float(ENERGY_KWH * np.mean(
            chosen - np.minimum(actual_next, actual_now)))
        # Exclude nearly tied alternatives from direction accuracy.
        meaningful = abs(delta_true.to_numpy()) > 0.02  # L/kWh
        n_decisions = int(meaningful.sum())
        if n_decisions:
            decision_accuracy = float(np.mean(
                choose_next[meaningful] ==
                (delta_true.to_numpy()[meaningful] < 0)))

    # Weather sensitivity: predicted change in WUE per +1 deg F wet bulb,
    # holding dry-bulb fixed. Only use physically permissible points.
    eligible = test[TDB].to_numpy() >= test[TWB].to_numpy() + 0.5
    local_slope = np.nan
    slope_p10, slope_p90 = np.nan, np.nan
    if eligible.any():
        low, high = test.loc[eligible].copy(), test.loc[eligible].copy()
        low[TWB] -= 0.5
        high[TWB] += 0.5
        slope = predict(high) - predict(low)  # degrees F gap = 1
        local_slope = float(np.median(slope))
        slope_p10, slope_p90 = map(float, np.percentile(slope, [10, 90]))

    return dict(
        n_test=len(test), WUE_MAE=float(mean_absolute_error(y, p)),
        WUE_R2=float(r2_score(y, p)),
        worst_wetbulb_quartile_MAE=float(worst_regime),
        n_24h_pairs=len(pairs), delta_WUE_MAE=delta_mae,
        n_non_tie_decisions=n_decisions, decision_accuracy=decision_accuracy,
        scheduling_regret_L_per_1000kWh=regret_l,
        dWUE_dTwb_median_per_F=local_slope,
        dWUE_dTwb_p10_per_F=slope_p10,
        dWUE_dTwb_p90_per_F=slope_p90,
    )


def run(path, test_city=None):
    df = pd.read_csv(path, parse_dates=["TIMESTAMP"])
    columns = KEY + [TWB, TDB] + ON_SITE
    missing = set(columns) - set(df.columns)
    if missing:
        raise ValueError(f"Missing expected Ren Research columns: {sorted(missing)}")
    if "DATA_AVAILABILITY_WEATHER" in df:
        df = df.loc[df["DATA_AVAILABILITY_WEATHER"] == 1]
    df = (df.dropna(subset=columns)
            .drop_duplicates(subset=KEY)
            .sort_values("TIMESTAMP").copy())

    if test_city is None:
        times = df.TIMESTAMP.drop_duplicates().sort_values()
        cutoff = times.iloc[int(0.75 * len(times))]
        train = df.loc[df.TIMESTAMP < cutoff].copy()
        test = df.loc[df.TIMESTAMP >= cutoff].copy()
        split_label = f"time holdout starting {cutoff}"
    else:
        if test_city not in set(df.CITY):
            raise ValueError(f"Unknown city {test_city!r}")
        train = df.loc[df.CITY != test_city].copy()
        test = df.loc[df.CITY == test_city].copy()
        split_label = f"unseen-city holdout: {test_city}"
    if len(train) < 20 or len(test) < 20:
        raise ValueError("Not enough train/test rows for a meaningful comparison.")

    print(f"Split: {split_label}; train={len(train)}, test={len(test)}")
    print("Targets: MODELED WUE (L/kWh-electric); NOT measured W or dW/dQ.\n")
    results = []
    for target in ON_SITE:
        for level in ["constant", "linear", "piecewise"]:
            predict, knot, jump = fit_level(train, target, level)
            test2 = test.copy()
            test2["prediction"] = predict(test2)
            row = evaluate(test2, target, "prediction", predict)
            row.update(target=target.replace("ONSITEWUE", ""),
                       model=level, knot_F=knot if level == "piecewise" else np.nan,
                       discrete_regime=jump if level == "piecewise" else False)
            results.append(row)
    scores = pd.DataFrame(results).set_index(["target", "model"])
    with pd.option_context("display.max_columns", None, "display.width", 250):
        print(scores.round(3).to_string())
    print("\nThe delta and decision columns evaluate a same-demand, 24h scheduling proxy.")
    print("They do NOT validate cooling-mode feasibility, electrical tradeoffs, or physical dW/dQ.")
    return scores


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("water_dataset_for_sustain.csv", help="Ren Research hourly CSV or pasted .txt CSV")
    parser.add_argument("--test-city", default=None,
                        help="Hold out this city instead of holding out the latest 25% of timestamps")
    args = parser.parse_args()
    run(args.file, args.test_city)
