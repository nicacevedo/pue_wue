"""Power time series on an unseen GPU job: A100, gpt2-xl sweep (~2 s samples). Models fit on the other LLMs'
per-config means (same fit/forms as make_figs.py), then applied sample by sample. Run from the bundle folder."""
import numpy as np, pandas as pd
from scipy.optimize import lsq_linear
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

exec(open("Power_Models_figs/make_figs.py").read().split("NAME = ")[0].split("# ---------------- model blocks")[1]
     .split("\n", 1)[1])                                  # block / X / fit / pred (shared model code)

GPU, JOB = "A100", "gpt2-xl"
agg = pd.read_csv(f"external_gpu_power_benchmark/aggregation_results/mfu_aggregated_per_config_{GPU}.csv")
agg = agg[agg.model_name != "baseline"]
QMAX = agg.mfu_percentage_mean.max()
tr = agg[agg.model_name.str.split("/").str[-1] != JOB]
Z = lambda d, m, f, u: np.column_stack([d[m] / 100, (d.dtype == "float32").astype(float), d[u] / 100])

raw = pd.read_csv(f"external_gpu_power_benchmark/benchmark_results/mfu_benchmark_results_{GPU}_128.csv")
ts = raw[(raw.model_name.str.split("/").str[-1] == JOB) & (raw.dtype == "bfloat16") & (raw.context_window == 512)
         & (raw.cooldown_seconds == 0) & (raw.warmup_iterations == 0)].copy()
ts["t"] = (pd.to_datetime(ts.timestamp) - pd.to_datetime(ts.timestamp).iloc[0]).dt.total_seconds() / 60
qtr, qts = tr.mfu_percentage_mean / QMAX, ts.mfu_percentage / QMAX

pred_ = {}
for name, m, act in [("P1", "lin", False), ("P3", "kink", False), ("P4", "kink", True)]:
    ztr = Z(tr, "memory_utilization_mean", "dtype", "gpu_utilization_mean") if act else None
    zts = Z(ts, "memory_utilization", "dtype", "gpu_utilization") if act else None
    c = fit(qtr.to_numpy(), tr.power_draw_watts_mean.to_numpy(), m, ztr)
    pred_[name] = pred(qts.to_numpy(), c, m, zts)

P = ts.power_draw_watts.to_numpy()
fig, ax = plt.subplots(figsize=(10, 3.6))
ax.plot(ts.t, P, color="0.6", lw=1, label="measured")
for (name, p), col in zip(pred_.items(), ["#2a78d6", "#1baf7a", "#eda100"]):
    ax.plot(ts.t, p, color=col, lw=1.8, label=f"{name} ({100 * abs(p - P).sum() / P.sum():.1f}%)")
for b, g in ts.groupby("batch_size"):
    ax.text(g.t.mean(), P.max() * 1.04, f"b={b}", ha="center", fontsize=8, color="0.4")
ax.set(xlabel="Time (min)", ylabel="Power (W)", ylim=(0, P.max() * 1.12),
       title=f"{GPU}, unseen job ({JOB}): power over time (legend: WAPE)")
ax.title.set_ha("left"); ax.title.set_x(0); ax.legend(fontsize=8, ncol=4, loc="lower right"); ax.grid(alpha=.3)
fig.tight_layout(); fig.savefig("Power_Models_figs/power_timeseries.png", dpi=150)
print({k: round(100 * abs(p - P).sum() / P.sum(), 1) for k, p in pred_.items()})
