"""Electricity-related off-site water and CO2 for the simulated data center (average attribution; no optimizer change).
Data (public, in 'Real Traces for Simulation/eia/'):
  EIA thermoelectric cooling water 2024 (plant-month generation, water withdrawal and consumption, fuel MMBtu, cooling type)
  EIA-930 2024 Jan-Jun BALANCE (hourly net generation by fuel) and INTERCHANGE (hourly flows between balancing areas)
  EPA GHG Emission Factors Hub 2025, Table 1 (kg CO2 per MMBtu)
  EIA-930 NYIS workbook (published hourly CO2 intensity of consumed electricity: benchmark)
  IESO hourly generator output by fuel, 2024 ('Real Traces for Simulation/ieso/')
Outputs: my_docs_md/Results/offsite_accounting[_sens_chp_*].md, Offsite_figs/nyis_intensity.png, Offsite_figs/datacenter_days.csv.  Run: python offsite_accounting.py"""
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

import sys
# CHP plants: their cooling water also serves useful heat, but only electricity is in the denominator (no heat output
# in this file). --chp=industrial (default): drop sector "Industrial CHP" (process heat dominates; e.g. the Delaware City
# refinery, 289 L/kWh); --chp=none: keep all plants; --chp=all: drop every CHP generator (sensitivities).
CHP = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--chp=")), "industrial")
assert CHP in ("industrial", "none", "all"), CHP
D, OUT = Path("Real Traces for Simulation/eia"), Path("Offsite_figs" if CHP == "industrial" else f"Offsite_figs/sens_chp_{CHP}"); OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False, "font.size": 9})
GAL = 3.785411784                                   # L per gallon (gal/MWh * GAL / 1000 = L/kWh)
EF_FUEL = {"Natural Gas Consumption (MMBTU)": 53.06, "Petroleum Consumption (MMBTU)": (73.96 + 75.10) / 2,  # EPA Hub 2025
           "Coal Consumption (MMBTU)": 95.52, "Other Gas Consumption (MMBTU)": 53.06}   # biomass: biogenic, excluded
HYDRO_EVAP = 4491 * GAL / 1e3                       # L/kWh, Macknick et al. (2012) pooled median: high-attribution scenario
NUC_OT = 269 * GAL / 1e3                            # L/kWh, Macknick once-through nuclear median: 'high' case for reported-zero plants
MONTH, DAYS = 5, ["2024-05-13", "2024-05-14", "2024-05-15", "2024-05-16", "2024-05-17"]
md = []

# ---------- 1. Plant-weighted intensities by fuel and region (EIA cooling water file, 2024) ----------
c = pd.read_excel(D / "Cooling_Boiler_Generator_Data_Summary_2024.xlsx", header=2)
c.columns = [str(x).strip() for x in c.columns]; c = c.replace(r"^\s*$", np.nan, regex=True)
num = lambda k: pd.to_numeric(c[k], errors="coerce")
c["gen"] = sum(num(k).fillna(0) for k in ["Net Generation from Steam Turbines (MWh)",
           "Net Generation Associated with Single Shaft Combined Cycle Units (MWh)", "Net Generation Associated with Combined Cycle Gas Turbines (MWh)"])
c["cons"], c["wd"] = num("Water Consumption Volume (Million Gallons)") * 1e6 * GAL, num("Water Withdrawal Volume (Million Gallons)") * 1e6 * GAL   # L
c["co2"] = sum(num(k).fillna(0) * f for k, f in EF_FUEL.items())                                          # kg
FUEL = {"NUC": "Nuclear", "NG": "Natural Gas", "DFO": "Petroleum", "RFO": "Petroleum", "KER": "Petroleum", "JF": "Petroleum",
        "BIT": "Coal", "SUB": "Coal", "LIG": "Coal", "RC": "Coal", "WC": "Coal"}
c["fuel"] = c["Generator Primary Energy Source Code"].map(FUEL).fillna("Other")
if CHP == "industrial": c = c[c["Sector"].astype(str).str.strip() != "Industrial CHP"]
elif CHP == "all": c = c[c["Combined Heat and Power Generator?"].astype(str).str.strip() != "Y"]
REGION = {"NYIS": ["NY"], "ISNE": ["CT", "MA", "ME", "NH", "RI", "VT"], "PJM": ["PA", "NJ", "MD", "DE", "DC", "VA", "WV", "OH"]}
MONTHS = range(1, 7)                                 # Jan-Jun, same period as the EIA-930 files
c["cool"] = c["923 Cooling Type"].fillna("NA"); c["dry"] = c.cool.str.startswith("D")   # DC / DV: dry cooling, no cooling water
def intensity(states, months, gen930, scale):        # L/kWh (cons, wd) and kg/kWh by fuel; central and low water bounds
    s = c[c.State.isin(states) & c.Month.isin(months) & (c.gen > 0)].copy()
    s["cons0"] = np.where(s.cons.notna(), s.cons, np.where(s.wd.notna() | s.dry, 0., np.nan))   # wd-only rows: consumption not reported -> 0
    s["wd0"] = np.where(s.wd.notna(), s.wd, np.where(s.dry, 0., np.nan))
    out = {}
    for f, g in s.groupby("fuel"):
        rep_ = g[g.cons0.notna() & g.wd0.notna()]                                 # rows with water known (reported or dry)
        rate = rep_.groupby("cool")[["cons0", "wd0", "gen"]].sum(); rate = rate[["cons0", "wd0"]].div(rate.gen, axis=0)
        mis = g[g.cons0.isna() | g.wd0.isna()]                                    # wet cooling, water not reported
        imp = {k: (mis.gen.astype(float) * pd.to_numeric(mis.cool.astype(object).map(rate[k].to_dict()), errors="coerce")
                  .fillna(rep_[k].sum() / max(rep_.gen.sum(), 1))).sum() for k in ("cons0", "wd0")}
        g_all = max(g.gen.sum(), gen930.get(f, 0.)) if (scale and f in ("Natural Gas", "Petroleum")) else g.gen.sum()   # outside file: CTs, no cooling water
        ot0 = g[(f == "Nuclear") & g.cool.str.startswith("O") & (g.cons.fillna(0) <= 0)].gen.sum()    # once-through, zero reported
        out[f] = dict(cons=(rep_.cons0.sum() + imp["cons0"]) / g_all / 1e3, wd=(rep_.wd0.sum() + imp["wd0"]) / g_all / 1e3,
                      cons_low=rep_.cons0.sum() / g_all / 1e3, wd_low=rep_.wd0.sum() / g_all / 1e3,
                      cons_high=(rep_.cons0.sum() + imp["cons0"] + 1e3 * NUC_OT * ot0) / g_all / 1e3, wd_high=(rep_.wd0.sum() + imp["wd0"]) / g_all / 1e3,
                      co2=g.co2.sum() / g.gen.sum() / 1e3, gen_TWh=g_all / 1e6, file=g.gen.sum() / g_all,
                      known=rep_.gen.sum() / g_all, dry=g[g.dry].gen.sum() / g_all)
    return pd.DataFrame(out).T
B = pd.read_csv(D / "EIA930_BALANCE_2024_Jan_Jun.csv", thousands=",", low_memory=False)
X = pd.read_csv(D / "EIA930_INTERCHANGE_2024_Jan_Jun.csv", thousands=",", low_memory=False)
F930 = {"Coal": "Coal", "Natural Gas": "Natural Gas", "Nuclear": "Nuclear", "All Petroleum Products": "Petroleum",
        "Hydropower and Pumped Storage": "Hydro", "Solar": "Solar", "Wind": "Wind", "Other Fuel Sources": "Other", "Unknown Fuel Sources": "Other"}
def gen930(ba):                                                                    # MWh, Jan-Jun; fuels sharing a label are added
    out = {}
    for k, v in F930.items():
        out[v] = out.get(v, 0.) + pd.to_numeric(B[B["Balancing Authority"] == ba][f"Net Generation (MW) from {k} (Adjusted)"], errors="coerce").clip(lower=0).sum()
    return out
I = {r: intensity(st, MONTHS, gen930(r), r != "PJM") for r, st in REGION.items()}   # PJM states only approximate its footprint: no scaling
md += ["### 1. Plant-weighted intensities, Jan–Jun 2024 (EIA cooling water file; EPA CO2 factors)\n",
       "Central: wet-cooled plants without water data take their cooling type's reported rate. Low: they take zero. High: central, plus once-through nuclear plants reporting zero consumption at Macknick's once-through median (1.02 L/kWh). Dry-cooled plants take zero. NYIS and ISNE gas/oil: generation outside the file (EIA-930 total; mostly combustion turbines) takes zero water.\n",
       "| region | fuel | consumption central / low / high (L/kWh) | withdrawal central / low (L/kWh) | CO2 (kg/kWh) | generation (TWh) | in file | water known | dry-cooled |",
       "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
for r, t in I.items():
    for f, x in t.iterrows():
        md.append(f"| {r} | {f} | {x.cons:.2f} / {x.cons_low:.2f} / {x.cons_high:.2f} | {x['wd']:.1f} / {x.wd_low:.1f} | {x.co2:.3f} | {x.gen_TWh:.1f} | {100*x.file:.0f}% | {100*x.known:.0f}% | {100*x.dry:.0f}% |")
nyc = c[(c.State == "NY") & (c.fuel == "Nuclear") & (c.gen > 0)].groupby("Plant Name").agg(gen=("gen", "sum"), cons=("cons", "sum"), wd=("wd", "sum"),
       cool=("923 Cooling Type", "first"))
md += ["\nNY nuclear by plant, 2024 (L/kWh): " + "; ".join(f"{p} ({r.cool}): cons {r.cons/r.gen/1e3:.2f}, wd {r.wd/r.gen/1e3:.0f}" for p, r in nyc.iterrows())]

# ---------- 2. Hourly NYIS mix (EIA-930): generation-based and consumption-based (one-step import adjustment) ----------
t_of = lambda s: pd.to_datetime(s, format="%m/%d/%Y %I:%M:%S %p") - pd.Timedelta(hours=1)   # hour start, local time
def mix(ba):
    b = B[B["Balancing Authority"] == ba].copy(); b["t"] = t_of(b["Local Time at End of Hour"])
    g = pd.DataFrame(np.column_stack([pd.to_numeric(b[f"Net Generation (MW) from {k} (Adjusted)"], errors="coerce").fillna(0).clip(lower=0).values
                                      for k in F930]), columns=list(F930.values()), index=b.t)   # duplicate labels kept, summed below
    return g.T.groupby(level=0).sum().T                                          # MW by fuel, hourly
def ieso():                                                                       # Ontario hourly output by fuel (EST, hour ending)
    import xml.etree.ElementTree as ET
    ns = {"i": "http://www.ieso.ca/schema"}; rows = []; m = {"NUCLEAR": "Nuclear", "GAS": "Natural Gas", "HYDRO": "Hydro", "WIND": "Wind",
                                                           "SOLAR": "Solar", "BIOFUEL": "Other"}
    for dd in ET.parse(Path("Real Traces for Simulation/ieso/PUB_GenOutputbyFuelHourly_2024.xml")).getroot().iter("{http://www.ieso.ca/schema}DailyData"):
        day = pd.Timestamp(dd.find("i:Day", ns).text)
        for hd in dd.findall("i:HourlyData", ns):
            t = day + pd.Timedelta(hours=int(hd.find("i:Hour", ns).text))         # hour start in EDT = (hour ending EST) - 1 + 1
            for ft in hd.findall("i:FuelTotal", ns):
                o = ft.find("i:EnergyValue/i:Output", ns)
                rows.append((t, m.get(ft.find("i:Fuel", ns).text, "Other"), float(o.text) if o is not None and o.text else 0.))
    return pd.DataFrame(rows, columns=["t", "fuel", "MW"]).pivot_table(index="t", columns="fuel", values="MW", aggfunc="sum").fillna(0)
FUELS = ["Coal", "Natural Gas", "Nuclear", "Petroleum", "Other", "Hydro", "Solar", "Wind"]
def factors(region, hydro, bound):                                                # L/kWh or kg/kWh by fuel; bound: low/central/high
    t = I[region]; get = lambda f, k: float(t.loc[f, k]) if f in t.index else 0.
    kc, kw = {"low": ("cons_low", "wd_low"), "central": ("cons", "wd"), "high": ("cons_high", "wd_high")}[bound]
    return {"cons": {f: hydro if f == "Hydro" else get(f, kc) for f in FUELS}, "wd": {f: get(f, kw) for f in FUELS},
            "co2": {f: get(f, "co2") for f in FUELS}}
def gen_intensity(g, fac):
    return {k: sum(g[f] * fac[k].get(f, 0.) for f in g.columns) / g.sum(axis=1) for k in fac}
G = {ba: mix(ba) for ba in ("NYIS", "ISNE", "PJM")}; G["IESO"] = ieso()
x = X[X["Balancing Authority"] == "NYIS"].copy(); x["t"] = t_of(x["Local Time at End of Hour"])
imp = (-x.pivot_table(index="t", columns="Directly Interconnected Balancing Authority", values="Interchange (MW)", aggfunc="sum").fillna(0)).clip(lower=0)
sel = lambda s: s[(s.index >= pd.Timestamp(DAYS[0])) & (s.index < pd.Timestamp(DAYS[-1]) + pd.Timedelta(days=1))]
gN, impN = sel(G["NYIS"]), sel(imp); tot = gN.sum(axis=1) + impN.sum(axis=1)
SCEN = [(0., "central"), (0., "low"), (0., "high"), (HYDRO_EVAP, "central")]
res = {}
for hyd, low in SCEN:
    fN = factors("NYIS", hyd, low)
    src = {"ISNE": gen_intensity(sel(G["ISNE"]), factors("ISNE", hyd, low)), "PJM": gen_intensity(sel(G["PJM"]), factors("PJM", hyd, low)),
           "IESO": gen_intensity(sel(G["IESO"]).reindex(gN.index).ffill(), fN),              # Ontario fleet at NY per-fuel factors
           "HQT": {"cons": hyd + 0 * tot, "wd": 0 * tot, "co2": 0 * tot}}                     # Hydro-Quebec: hydro
    gen = gen_intensity(gN, fN)
    con = {k: (gen[k] * gN.sum(axis=1) + sum(impN.get(j, 0) * src[j][k] for j in src)) / tot for k in gen}
    res[(hyd, low)] = dict(gen=gen, con=con)
C, LO, HI, EV = SCEN                                                                # central, low, high, hydro evaporation
sh = gN.div(gN.sum(axis=1), axis=0).mean(); ish = impN.sum().sum() / tot.sum()
on_ = sel(G["IESO"]); on_ = on_.div(on_.sum(axis=1), axis=0).mean()
# EIA's published hourly consumption-based CO2 intensity (benchmark)
P = pd.read_excel(D / "NYIS.xlsx", "Published Hourly Data")
P["t"] = pd.to_datetime(P["Local date"]) + pd.to_timedelta(P["Hour"] - 1, unit="h"); P = P.set_index("t")
eia_con = sel(pd.to_numeric(P["CO2 Emissions Intensity for Consumed Electricity"], errors="coerce")).reindex(gN.index)
eia_gen = sel(pd.to_numeric(P["CO2 Emissions Intensity for Generated Electricity"], errors="coerce")).reindex(gN.index)
u, lbs = 1., 0.45359237                                                            # EIA intensities are in lbs CO2 per kWh
md += ["\n### 2. NYIS hourly intensity, May 13–17 2024 (EIA-930; imports incl. Ontario from IESO)\n",
       "EIA-930 NYIS generation shares: " + ", ".join(f"{f} {100*v:.1f}%" for f, v in sh.items() if v > .0005)
       + f". Imports = {100*ish:.1f}% of supply (" + ", ".join(f"{k} {impN[k].sum()/impN.sum().sum()*100:.0f}%" for k in impN.columns if impN[k].sum() > 0)
       + "). Ontario mix (IESO): " + ", ".join(f"{f} {100*v:.0f}%" for f, v in on_.items() if v > .005) + ".\n",
       "| basis | gas/nuclear water | hydro | consumption (L/kWh) | withdrawal (L/kWh) | CO2 (kg/kWh) |", "|---|---|---|---:|---:|---:|"]
for (hyd, low), r in res.items():
    for b_ in ("gen", "con"):
        v = r[b_]; md.append(f"| {'generation' if b_ == 'gen' else 'consumption (imports)'} | {low} | {'evaporation' if hyd else '0'} | "
                             f"{v['cons'].mean():.2f} | {v['wd'].mean():.1f} | {v['co2'].mean():.3f} |")
md += [f"\nEIA published CO2 intensity (benchmark): generated {eia_gen.mean()*lbs/u:.3f}, consumed {eia_con.mean()*lbs/u:.3f} kg/kWh "
       f"(ours: {res[C]['gen']['co2'].mean():.3f}, {res[C]['con']['co2'].mean():.3f}); hourly correlation (consumed) "
       f"{np.corrcoef(eia_con.values, res[C]['con']['co2'].values)[0,1]:.2f}."]
fig, ax = plt.subplots(1, 2, figsize=(10, 3.2)); hh = np.arange(len(gN))
ax[0].plot(hh, res[C]["con"]["co2"].values, label="this calculation"); ax[0].plot(hh, eia_con.values * lbs / u, label="EIA published")
ax[1].plot(hh, res[C]["con"]["wd"].values, label="central"); ax[1].plot(hh, res[LO]["con"]["wd"].values, label="low")
ax[0].set(ylabel="kg CO2 per kWh consumed", xlabel="Hour (May 13–17 2024)"); ax[1].set(ylabel="L withdrawn per kWh consumed", xlabel="Hour (May 13–17 2024)")
ax[0].legend(); ax[1].legend(); fig.tight_layout(); fig.savefig(OUT / "nyis_intensity.png", dpi=150, bbox_inches="tight"); plt.close(fig)

# ---------- 3. Data center (tower-only, NYC week): on-site vs off-site per kWh IT (consumption-based) ----------
h = pd.read_csv("Sim_figs/test/tower_only/cooling_sim_hourly.csv"); h = h[h.combo == "P3-W0-C3"].reset_index(drop=True)
md += ["\n### 3. Tower-only data center, NYC week: on-site vs off-site (per kWh IT; off-site consumption-based)\n",
       "| day | on-site cons (L) | on-site wd (L) | off-site cons, central / low / high (L) | off-site cons, hydro evap. (L) | off-site wd, central / low (L) | CO2 (kg) |",
       "|---|---:|---:|---:|---:|---:|---:|"]
dc = []
for d, g in h.groupby("day", sort=False):
    i = slice(DAYS.index(d) * 24, DAYS.index(d) * 24 + 24); e, it = g.P_fac.values, g.P_IT.sum()
    f = lambda sc, k: float((e * res[sc]["con"][k].values[i]).sum() / it)
    dc.append(dict(day=d, PUE=e.sum() / it, on_cons=1e3 * g.V_cons.sum() / it, on_wd=1e3 * g.V_wd.sum() / it, off_cons=f(C, "cons"),
                   off_cons_high=f(HI, "cons"), off_cons_hydro=f(EV, "cons"), off_wd=f(C, "wd"), co2=f(C, "co2")))
    md.append(f"| {d} | {1e3*g.V_cons.sum()/it:.2f} | {1e3*g.V_wd.sum()/it:.2f} | {f(C,'cons'):.2f} / {f(LO,'cons'):.2f} / {f(HI,'cons'):.2f} | "
              f"{f(EV,'cons'):.2f} | {f(C,'wd'):.1f} / {f(LO,'wd'):.1f} | {f(C,'co2'):.3f} |")

pd.DataFrame(dc).to_csv(OUT / "datacenter_days.csv", index=False, float_format="%.4g")   # per kWh IT (Summary Fig. 5)

# ---------- 4. Wet vs dry (two-plant model): break-even and hourly total-water change ----------
co2c = res[C]["con"]["co2"].mean()
md += ["\n### 4. Wet → dry: break-even grid water intensity\n",
       "Moving heat from the tower to the dry plant saves on-site water ΔW but uses ΔE more electricity. Total water falls only if the grid's water intensity is below ω* = ΔW/ΔE.\n",
       "| case | kWh per m³ saved | ω* consumption (L/kWh) | ω* withdrawal (L/kWh) | CO2 per m³ saved (kg) |", "|---|---:|---:|---:|---:|"]
KS = []                                                                              # (case, kWh per m3 saved) for section 5
def be(label, dE_kWh, dW_m3):
    KS.append((label, dE_kWh / dW_m3))
    w = 1e3 * dW_m3 / dE_kWh; md.append(f"| {label} | {dE_kWh/dW_m3:.0f} | {w:.1f} | {w*4/3:.1f} | {co2c*dE_kWh/dW_m3:.0f} |")
for path, tag in (("Sim_figs/cooling_sim_frontier.csv", "synthetic"), ("Sim_figs/test/cooling_sim_frontier.csv", "NYC")):
    F = pd.read_csv(path); F = F[F.combo == "P3-W0-C3"]
    for d, g in F.groupby("day", sort=False):
        g = g.set_index("scarcity"); a, z = g.loc[0], g.loc[50]
        if a.V_cons - z.V_cons > 1e-3: be(f"{tag} {d}: water value $0 → $50/m³", 1e3 * (z.E_fac - a.E_fac), a.V_cons - z.V_cons)
S = pd.read_csv("Sim_figs/test/sweep.csv"); S = S[S.combo == "P3-W0-C3"]
for ad in (0., .12, .24):
    a, z = S[(S.tower_cap == .75) & (S.adder == ad)], S[(S.tower_cap == .25) & (S.adder == ad)]
    be(f"NYC 5 days: tower capacity 75% → 25% (adder ${ad:.2f})", 1e3 * (z.E_fac.sum() - a.E_fac.sum()), a.V_cons.sum() - z.V_cons.sum())
md += [f"\nCO2 per m³ uses the NYIS consumption-based average {co2c:.3f} kg/kWh. ω* withdrawal assumes on-site withdrawal = 4/3 × consumption (C = 4)."]
# hourly: re-solve the NYC frontier's cooling split hour by hour at water value $0 and $50/m3 (jobs fixed, reference models)
import sys; sys.argv = ["cooling_sim.py", "--real"]; src = open("cooling_sim.py").read(); NS = {"__name__": "cooling_sim"}
exec(src[:src.index("# Simulate and store results")], NS)
HR = pd.read_csv("Sim_figs/test/cooling_sim_hourly.csv"); HR = HR[HR.combo == "P3-W0-C3"]
md += ["\n**Hourly total-water change, NYC two-plant, water value $0 → $50/m³** (−ΔW on-site + Σ ω_t ΔE_t; L per m³ of on-site water saved; < 0: total falls)\n",
       "| day | consumption: central | low | high | hydro evap. | withdrawal: central | low | CO2 (kg per m³) |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
def net_row(label, dE, dW, i):                                                     # dE kWh per hour (> 0), dW m3 saved in total
    net = lambda sc, k, mult: (-1e3 * mult * dW + (res[sc]["con"][k].values[i] * dE).sum()) / dW
    md.append(f"| {label} | {net(C,'cons',1):+.0f} | {net(LO,'cons',1):+.0f} | {net(HI,'cons',1):+.0f} | {net(EV,'cons',1):+.0f} | "
              f"{net(C,'wd',4/3):+.0f} | {net(LO,'wd',4/3):+.0f} | {(res[C]['con']['co2'].values[i] * dE).sum() / dW:.0f} |")
for d in DAYS:
    tdb, twb = NS["use"](d); hd = HR[HR.day == d]; x_, g_ = hd.x.values, hd.train.values; o = []
    for cs in (0., 50.):
        Gf = NS["flows"](x_[:, None], g_[:, None], NS["SPLIT"][None, :], 3, 0, 3, tdb, twb, cs)
        sp = NS["SPLIT"][np.where(~Gf["ok"] | (Gf["P_fac"] > NS["P_DC_MAX"]), np.inf, Gf["cost"]).argmin(axis=1)]
        o.append(NS["flows"](x_, g_, sp, 3, 0, 3, tdb, twb, cs))
    dE, dW = o[1]["P_fac"] - o[0]["P_fac"], o[0]["V_cons"] - o[1]["V_cons"]          # kWh per hour, m3 per hour
    net_row(d, dE, dW.sum(), slice(DAYS.index(d) * 24, DAYS.index(d) * 24 + 24))
# hourly: tower capacity 75% -> 25% (two-plant; schedules and splits re-solved as in --sweep, water value C_SCARCE)
md += ["\n**Hourly total-water change, NYC 5 days, tower capacity 75% → 25%** (schedules re-solved; L per m³ of on-site water saved)\n",
       "| price adder | consumption: central | low | high | hydro evap. | withdrawal: central | low | CO2 (kg per m³) |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
for ad in (0., .12, .24):
    o = {}
    for tf in (.75, .25):
        NS["design"](tf); NS["DAYS"].update(NS["real_days"](ad)); e_, v_ = [], []
        for d in DAYS:
            tdb, twb = NS["use"](d); x_, g_, sp = NS["solve"](3, 0, 3, tdb, twb)
            f_ = NS["flows"](x_, g_, sp, 3, 0, 3, tdb, twb); e_.append(f_["P_fac"]); v_.append(f_["V_cons"])
        o[tf] = np.concatenate(e_), np.concatenate(v_)
    net_row(f"${ad:.2f}", o[.25][0] - o[.75][0], o[.75][1].sum() - o[.25][1].sum(), slice(None))

# ---------- 5. Marginal bounds: which generator responds? (consequential direction, not attribution) ----------
# Gas units by cooling technology (EIA 2024 Jan-Jun, rows with water reported; dry = 0 water). The responding (marginal)
# unit's technology, not its fuel, sets the sign of the withdrawal change. Turbines without cooling behave like "dry".
g5 = c[(c["Generator Primary Energy Source Code"] == "NG") & c.Month.isin(MONTHS) & (c.gen > 0)].copy()
g5["cls"] = g5.cool.astype(str).str[0].map({"D": "dry or no cooling water", "R": "recirculating (tower)", "O": "once-through"})
g5["cons0"], g5["wd0"] = np.where(g5.dry, 0., g5.cons), np.where(g5.dry, 0., g5.wd)
st5 = sum(REGION.values(), [])
r5 = g5[g5.State.isin(st5) & g5.cls.notna() & g5.cons0.notna() & g5.wd0.notna()].groupby("cls")
TECH = pd.DataFrame({"cons": r5.cons0.sum() / r5.gen.sum() / 1e3, "wd": r5.wd0.sum() / r5.gen.sum() / 1e3,
                     "plants": r5["Plant Name"].nunique(), "TWh": r5.gen.sum() / 1e6})
md += ["\n### 5. Marginal bounds: total water change if one kind of gas unit supplies the extra electricity\n",
       "Gas units in NY + ISO-NE + PJM core states by cooling technology (EIA 2024 Jan-Jun, generation-weighted, rows with water reported):\n",
       "| technology | plants | TWh | consumption (L/kWh) | withdrawal (L/kWh) |", "|---|---:|---:|---:|---:|"]
md += [f"| {k} | {int(v.plants)} | {v.TWh:.1f} | {v.cons:.2f} | {v.wd:.1f} |" for k, v in TECH.iterrows()]
md += ["\nTotal change per m³ of on-site water saved (L): consumption −1000 + ω_cons·(kWh/m³); withdrawal −1333 + ω_wd·(kWh/m³) (C = 4).\n",
       "| case | kWh per m³ | " + " | ".join(f"{k}: cons / wd" for k in TECH.index) + " |", "|---|---:|" + "---:|" * len(TECH)]
for lab, k in KS:
    md.append(f"| {lab} | {k:.0f} | " + " | ".join(f"{-1e3 + v.cons * k:+.0f} / {-4e3 / 3 + v.wd * k:+.0f}" for _, v in TECH.iterrows()) + " |")
md += ["\nConsumption falls for every technology. Withdrawal falls unless the responding unit is once-through, where it rises by "
       "an order of magnitude more than the on-site saving. The direction of the withdrawal change is therefore conditional "
       "on the marginal unit's cooling technology; average attribution (section 4) cannot settle it."]

(Path("my_docs_md/Results") / ("offsite_accounting" + ("" if CHP == "industrial" else f"_sens_chp_{CHP}") + ".md")).write_text("\n".join(md) + "\n"); print("\n".join(md))
