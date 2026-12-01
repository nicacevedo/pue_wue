"""Slide 3 (where data-center water is used) and slide 10 (water models: priced vs capped) charts.
Data: LBNL 2024 and Virginia JLARC 2024 (slide 3); cooling_sim_totals.csv and Robustness R3 (slide 10)."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
OUT = Path(__file__).resolve().parent
plt.rcParams.update({"font.family": "Arial", "font.size": 13, "axes.edgecolor": "#BBBBBB", "axes.linewidth": 0.8,
                     "xtick.color": "#666666", "ytick.color": "#222222", "axes.labelcolor": "#444444"})
BLUE, ORANGE, AQUA, GRAY, INK = "#257de0", "#f47230", "#00b894", "#9a9a9a", "#222222"

def clean(ax):
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0); ax.grid(axis="x", color="#EEEEEE", lw=0.8); ax.set_axisbelow(True)

# ---- slide 3: two panels, each its own scale (no shared axis between different units)
fig, (a, b) = plt.subplots(1, 2, figsize=(12.0, 2.9), gridspec_kw={"width_ratios": [1, 1], "wspace": 0.55})
a.barh([1, 0], [66, 800], height=0.5, color=[AQUA, BLUE])
a.set_yticks([1, 0], ["On site", "At power plants"]); a.set_xlim(0, 980); a.invert_yaxis()
a.text(66 + 15, 1, "66", va="center", fontsize=14, color=INK); a.text(800 + 15, 0, "≈ 800", va="center", fontsize=14, color=INK)
a.set_title("US data centers, 2023: water consumed (billion liters)", loc="left", fontsize=14, color=INK, pad=10)
a.set_xlabel("about 12 times more water at power plants than on site", fontsize=12, color="#444444"); clean(a)
b.barh([1, 0], [6.7, 243], height=0.5, color=[GRAY, AQUA])
b.set_yticks([1, 0], ["Large office\n(most data centers)", "Largest data center"]); b.set_xlim(0, 300); b.invert_yaxis()
b.text(6.7 + 5, 1, "≤ 6.7", va="center", fontsize=14, color=INK); b.text(243 + 5, 0, "243", va="center", fontsize=14, color=INK)
b.set_title("Virginia, 2023: water received (million gallons per year)", loc="left", fontsize=14, color=INK, pad=10)
b.set_xlabel("one site received 36 times more than a large office", fontsize=12, color="#444444"); clean(b)
fig.savefig(OUT / "water_where.png", dpi=220, bbox_inches="tight"); plt.close(fig)

# ---- slide 10: per water model, three outcomes on one percent axis (same unit)
models = ["W1  heat only", "W2  heat + weather", "W3  heat × weather"]
cost = [0.20, 0.21, 0.05]          # max extra cost, priced water, feasible plans (10 days)
err = [37.1, 15.2, 9.9]            # max daily water error, priced runs (vs reference)
cap = [56, 70, 51]                 # plans that break the cap (20/36, 26/37, 19/37)
capn = ["20 of 36", "26 of 37", "19 of 37"]
fig, ax = plt.subplots(figsize=(12.0, 3.5))
h = 0.24
for i in range(3):
    y = i
    ax.barh(y - h, cost[i], height=h * 0.9, color=BLUE)
    ax.barh(y, err[i], height=h * 0.9, color=ORANGE)
    ax.barh(y + h, cap[i], height=h * 0.9, color=AQUA)
    ax.text(max(cost[i], 0) + 0.8, y - h, f"{cost[i]:.2f}%", va="center", fontsize=12, color=INK)
    ax.text(err[i] + 0.8, y, f"{err[i]:.0f}%", va="center", fontsize=12, color=INK)
    ax.text(cap[i] + 0.8, y + h, f"{cap[i]}%  ({capn[i]})", va="center", fontsize=12, color=INK)
ax.set_yticks(range(3), models, fontsize=14); ax.invert_yaxis(); ax.set_xlim(0, 85)
ax.set_xticks([0, 20, 40, 60, 80], ["0%", "20%", "40%", "60%", "80%"]); clean(ax)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=BLUE, label="Priced water: extra cost (max)"), Patch(color=ORANGE, label="Daily water error (max)"),
                   Patch(color=AQUA, label="Capped water: plans that break the cap")],
          loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False, fontsize=12.5, handlelength=1.2)
fig.savefig(OUT / "water_cap.png", dpi=220, bbox_inches="tight"); plt.close(fig)
print("ok")
