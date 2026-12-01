"""Figures + numbers for Power_Models.md (models 1-4 exactly as in the doc).
Same procedures as E2_full_models_and_diagnostics.ipynb (nested-model and GPU cells)."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import lsq_linear
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(sys.argv[1])
OUT = BASE / "Power_Models_figs"; OUT.mkdir(exist_ok=True)

INK, INK2, GRID = "#0b0b0b", "#52514e", "#e6e5e1"
C = {"P1: Line": "#2a78d6", "P2: Curve": "#eb6834", "P3: Jump + curve": "#1baf7a",
     "P4: P3 + mem + fp32": "#eda100", "P4: P3 + mem + fp32 + util": "#e87ba4"}
plt.rcParams.update({"font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.grid": True,
                     "grid.color": GRID, "grid.linewidth": .8, "axes.spines.top": False,
                     "axes.spines.right": False, "lines.linewidth": 2, "legend.frameon": False,
                     "figure.facecolor": "white", "axes.titleweight": "bold",
                     "axes.titlesize": 11, "axes.titlelocation": "left"})

# ---------------- model blocks: cols, slope basis, check points ----------------
def block(q, m):
    q = np.atleast_1d(np.asarray(q, float)); u = np.clip(q - .1, 0, None)
    lo = (q <= .1).astype(float)
    if m == "lin":  return [q], [np.ones_like(q)]
    if m == "quad": return [q, q*q], [np.ones_like(q), 2*q]
    return [np.minimum(q, .1), u, u*u], [lo, 1 - lo, 2*u]
CHECK = {"lin": [.5], "quad": [0., 1.], "kink": [.05, .1 + 1e-9, 1.]}

def X(q, m, Z=None):
    cols = [np.ones(len(np.atleast_1d(q)))] + block(q, m)[0]
    if Z is not None: cols += list(np.atleast_2d(Z.T))
    return np.column_stack(cols)

def fit(q, P, m, Z=None):
    A = X(q, m, Z); k = len(CHECK[m])
    Ginv = np.linalg.inv(np.column_stack(block(CHECK[m], m)[1]))
    As = np.column_stack([A[:, 0], A[:, 1:1+k] @ Ginv, A[:, 1+k:]])
    nz = A.shape[1] - 1 - k
    r = lsq_linear(As, np.asarray(P, float), bounds=([-np.inf] + [0.]*k + [-np.inf]*nz, np.inf))
    return np.r_[r.x[0], Ginv @ r.x[1:1+k], r.x[1+k:]]

pred = lambda q, c, m, Z=None: X(q, m, Z) @ c
slope = lambda q, c, m: np.column_stack(block(q, m)[1]) @ c[1:1+len(CHECK[m])]
NAME = {"lin": "P1: Line", "quad": "P2: Curve", "kink": "P3: Jump + curve"}
LOADM = list(NAME)

# =============================== CPU: SPECpower ===============================
V = pd.read_csv(BASE / "E2_analysis_output/E2_validated_input.csv")
V = V[V.groupby("result_id").target_pct.transform("size") == 11]
TRAIN, TEST = [0, 10, 30, 50, 70, 90, 100], [20, 40, 60, 80]
QG = np.linspace(0, 1, 101)
rows, secs, curves, meas = [], [], [], []
for rid, g in V.groupby("result_id"):
    g = g.sort_values("target_pct"); q = g.target_pct.to_numpy(float)/100; p = g.power_W.to_numpy(float)
    span = p[-1] - p[0]
    if span <= 0: continue
    hw, sp = g.hardware_group.iloc[0], g.split.iloc[0]
    tr = g.target_pct.isin(TRAIN).to_numpy(); te = ~tr
    for i in range(10):
        meas.append(dict(hw=hw, split=sp, qm=(q[i]+q[i+1])/2, s=(p[i+1]-p[i])/(q[i+1]-q[i])/span))
    for m in LOADM:
        c = fit(q[tr], p[tr], m); e = p[te] - pred(q[te], c, m)
        rows.append(dict(hw=hw, split=sp, model=NAME[m], WAPE=100*abs(e).sum()/p[te].sum()))
        curves.append(dict(hw=hw, split=sp, model=NAME[m], P=(pred(QG, c, m)-p[0])/span,
                           S=slope(QG, c, m)/span))
        for i in range(1, 9):          # interior intervals 10-20 ... 80-90 %, both ends held out
            keep = np.ones(11, bool); keep[i:i+2] = False
            cc = fit(q[keep], p[keep], m); yy = pred(q[i:i+2], cc, m)
            secs.append(dict(hw=hw, split=sp, model=NAME[m], rid=rid,
                             err=abs((yy[1]-yy[0]) - (p[i+1]-p[i]))/(q[i+1]-q[i])/span))
R = pd.DataFrame(rows); S = pd.DataFrame(secs)
cpu_w = R.groupby(["split", "model", "hw"]).WAPE.median().groupby(["split", "model"]).median().unstack(0)
cpu_s = (S.groupby(["split", "model", "rid", "hw"]).err.mean().groupby(["split", "model", "hw"]).median()
         .groupby(["split", "model"]).median().unstack(0))
print("CPU WAPE\n", cpu_w.round(3), "\nCPU secant\n", cpu_s.round(3))
print("CPU sweeps:", R[R.model == NAME["lin"]].shape[0], "hw groups:", R.hw.nunique())

M = pd.DataFrame(meas); CV = pd.DataFrame(curves)
dev = CV[CV.split == "DEV"]
fig, ax = plt.subplots(1, 3, figsize=(15, 4.3))
obsP = V[V.split == "DEV"].assign(y=lambda d: d.groupby("result_id").power_W.transform(
    lambda s: (s - s.iloc[0])/(s.iloc[-1]-s.iloc[0]))).groupby("target_pct").y.median()
for m in LOADM:
    d = dev[dev.model == NAME[m]]
    ax[0].plot(QG, np.median(np.stack(d.P), 0), color=C[NAME[m]], label=NAME[m])
    ax[1].plot(QG, np.median(np.stack(d.S), 0), color=C[NAME[m]], label=NAME[m])
ax[0].plot(obsP.index/100, obsP.values, "o", color=INK, ms=6, label="Measured")
ms = M[M.split == "DEV"].groupby(["hw", "qm"]).s.median().groupby("qm").median()
ax[1].plot(ms.index, ms.values, "o--", color=INK, ms=6, lw=1.2, label="Measured secant")
ax[0].set(title="A. Power vs load (median server)", xlabel="Load q", ylabel="(P − P_idle)/(P_max − P_idle)")
ax[1].set(title="B. Sensitivity dP/dq (median server)", xlabel="Load q", ylabel="dP/dq / (P_max − P_idle)")
dd = R[R.split == "DEV"].groupby(["model", "hw"]).WAPE.median()
bp = ax[2].boxplot([dd[NAME[m]].values for m in LOADM], tick_labels=[NAME[m] for m in LOADM],
                   showfliers=False, patch_artist=True, widths=.5, medianprops=dict(color=INK))
for b, m in zip(bp["boxes"], LOADM): b.set(facecolor=C[NAME[m]], alpha=.35, edgecolor=C[NAME[m]])
ax[2].set(title="C. Held-out error (loads 20/40/60/80 %)", ylabel="WAPE per server (%)")
for a in ax[:2]: a.legend(fontsize=8.5)
fig.suptitle("CPU servers (SPECpower, 754 hardware groups, DEV split)", x=.01, ha="left", color=INK2, fontsize=10)
fig.tight_layout(); fig.savefig(OUT / "cpu_specpower.png", dpi=160); plt.close(fig)

# =============================== GPU benchmark ===============================
SRC = BASE / "external_gpu_power_benchmark/aggregation_results"
raw = pd.concat([pd.read_csv(f).assign(gpu=f.stem.split("_")[-1]) for f in sorted(SRC.glob("*.csv"))],
                ignore_index=True)
idle = raw[raw.model_name == "baseline"].set_index("gpu").power_draw_watts_mean
D = raw[raw.model_name != "baseline"].copy()
D = D.assign(P=D.power_draw_watts_mean, mem=D.memory_utilization_mean/100, util=D.gpu_utilization_mean/100,
             fp32=(D.dtype == "float32").astype(float), llm=D.model_name.str.split("/").str[-1],
             P0=D.gpu.map(idle))
KEY = ["gpu", "model_name", "dtype", "context_window", "cooldown_seconds", "warmup_iterations"]
D["q"] = D.mfu_percentage_mean / D.groupby(KEY).mfu_percentage_mean.transform("max")   # per sweep
D["qd"] = D.mfu_percentage_mean / D.groupby("gpu").mfu_percentage_mean.transform("max")  # per device

# (a) per sweep: leave one interior batch size out
grow, gcur, gmeas, jumps = [], [], [], []
QA = np.linspace(.02, 1, 50)
for key, s in D.groupby(KEY):
    s = s.sort_values("q"); q, p = s.q.to_numpy(), s.P.to_numpy(); P0 = s.P0.iloc[0]; span = p[-1] - P0
    if len(q) != 7 or span <= 0: continue
    jumps.append(dict(gpu=key[0], jump=(p[0]-P0)/span))
    for k in range(len(q)-1):
        gmeas.append(dict(gpu=key[0], k=k, qm=(q[k]+q[k+1])/2, s=(p[k+1]-p[k])/(q[k+1]-q[k])/span))
    for m in LOADM:
        err = [p[i] - pred(q[i], fit(np.delete(q, i), np.delete(p, i), m), m)[0] for i in range(1, 6)]
        grow.append(dict(gpu=key[0], model=NAME[m], WAPE=100*np.abs(err).sum()/p[1:6].sum()))
        c = fit(q, p, m)
        gcur.append(dict(gpu=key[0], model=NAME[m], P=(pred(QA, c, m)-P0)/span, S=slope(QA, c, m)/span))
GR = pd.DataFrame(grow); GC = pd.DataFrame(gcur)
gpu_sweep = GR.groupby(["model", "gpu"]).WAPE.median().groupby("model").median()
print("GPU per-sweep LOO WAPE (median of GPU medians)\n", gpu_sweep.round(3))
print("idle->batch1 jump by GPU\n", pd.DataFrame(jumps).groupby("gpu").jump.median().round(2))

# (b) unseen job: one model per GPU, leave one LLM out
SPEC = {"P1: Line": ("lin", []), "P2: Curve": ("quad", []), "P3: Jump + curve": ("kink", []),
        "P4: P3 + mem + fp32": ("kink", ["mem", "fp32"]), "P4: P3 + mem + fp32 + util": ("kink", ["mem", "fp32", "util"])}
job = {}
for name, (m, z) in SPEC.items():
    pr = pd.Series(np.nan, D.index)
    for (g, L), te in D.groupby(["gpu", "llm"]):
        tr = D[(D.gpu == g) & (D.llm != L)]
        Z = (lambda d: d[z].to_numpy(float)) if z else (lambda d: None)
        pr[te.index] = pred(te.qd.to_numpy(), fit(tr.qd.to_numpy(), tr.P.to_numpy(), m, Z(tr)), m, Z(te))
    job[name] = pr
jw = pd.DataFrame({n: D.assign(p=p).groupby("gpu").apply(lambda d: 100*abs(d.p-d.P).sum()/d.P.sum())
                   for n, p in job.items()})
print("GPU unseen-job WAPE by GPU\n", jw.round(2), "\nmean\n", jw.mean().round(2))

fig, ax = plt.subplots(1, 4, figsize=(19, 4.3))
for m in LOADM:
    d = GC[GC.model == NAME[m]]
    ax[0].plot(QA, np.median(np.stack(d.P), 0), color=C[NAME[m]], label=NAME[m])
    ax[1].plot(QA, np.median(np.stack(d.S), 0), color=C[NAME[m]], label=NAME[m])
Dn = D.assign(y=(D.P - D.P0)/(D.groupby(KEY).P.transform("max") - D.P0))
ax[0].scatter(Dn.q, Dn.y, s=5, color=INK2, alpha=.15, label="Measured (all sweeps)")
ax[0].plot([0], [0], "s", color=INK, ms=7, label="Idle")
gm = pd.DataFrame(gmeas)
gms = gm.groupby("k").agg(qm=("qm", "median"), s=("s", "median"))
ax[1].plot(gms.qm, gms.s, "o--", color=INK, ms=6, lw=1.2, label="Measured secant (per batch step)")
ax[0].set(title="A. Power vs load", xlabel="Load q = MFU / max MFU", ylabel="(P − P_idle)/(P_max − P_idle)")
ax[1].set(title="B. Sensitivity dP/dq (median sweep)", xlabel="Load q", ylabel="dP/dq / (P_max − P_idle)")
names = list(SPEC); x = np.arange(len(names))
ax[2].bar(x, jw.mean().values, color=[C[n] for n in names], width=.6)
for xi, v in zip(x, jw.mean().values): ax[2].text(xi, v + .3, f"{v:.1f}", ha="center", color=INK, fontsize=9)
ax[2].set_xticks(x, [{"P3: Jump + curve": "P3:\nJump\n+ curve", "P4: P3 + mem + fp32": "P4:\n+ mem\n+ fp32", "P4: P3 + mem + fp32 + util": "P4:\n+ mem + fp32\n+ util"}.get(n, n.replace(": ", ":\n")) for n in names], fontsize=8)
ax[2].set(title="C. Unseen job (leave one LLM out)", ylabel="WAPE (%), mean over 6 GPUs"); ax[2].grid(axis="x")
best = "P4: P3 + mem + fp32 + util"
ax[3].scatter(D.P, job[best], s=6, alpha=.35, color=C[best])
lim = [0, D.P.max()*1.05]; ax[3].plot(lim, lim, "--", color=INK, lw=1)
ax[3].set(title="D. P4 (+ util), unseen job", xlabel="Measured P (W)", ylabel="Predicted P (W)", xlim=lim, ylim=lim)
for a in ax[:2]: a.legend(fontsize=8.5)
fig.suptitle("GPUs (LLM training benchmark: 6 GPUs, 7 LLMs, 392 sweeps)", x=.01, ha="left", color=INK2, fontsize=10)
fig.tight_layout(); fig.savefig(OUT / "gpu_benchmark.png", dpi=160); plt.close(fig)
print("saved", OUT)
