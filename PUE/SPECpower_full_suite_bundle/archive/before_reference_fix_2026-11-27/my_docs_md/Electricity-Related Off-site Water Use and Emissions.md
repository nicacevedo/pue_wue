# Electricity-related off-site water use and emissions

**Purpose.** The data center's electricity is generated elsewhere, and generation also uses water and emits CO₂. This file accounts for those off-site effects. It extends the cooling study and does not change the cooling model or the optimizer. **The numbers are preliminary accounting estimates:** average (not marginal) attribution, applied to the cooling study's simplified electricity boundary (no transmission losses or other facility auxiliaries). They are not a measured footprint. Code: `offsite_accounting.py` → `Offsite_figs/`.

## 1. Terms

| Quantity                                                           | Term used here                                                                                             |
| ------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------- |
| Cooling-tower evaporation, withdrawal, discharge                   | **On-site water use** (*Tower-Only Cooling - Results.md*)                                                  |
| Water consumed or withdrawn by the generators that supply the grid | **Electricity-related off-site water use**                                                                 |
| CO₂ from generating that electricity                               | **Estimated electricity-related CO₂** (location-based; not a complete Scope 2 inventory in CO₂-equivalent) |
| Purchased electricity                                              | **Grid electricity** = facility energy here (no on-site generation)                                        |

## 2. Method

Hourly grid electricity $E_t$ (kWh) times an hourly intensity:

$$W^{off,cons}=\sum_t E_t\,\omega^{cons}_t,\qquad W^{off,wd}=\sum_t E_t\,\omega^{wd}_t,\qquad G^{CO_2}=\sum_t E_t\,EF_t$$

- **Generation-based intensity:** $\omega_t=\sum_s x_{s,t}w_s$, with $x_{s,t}$ the hourly share of fuel $s$ in NYISO's generation and $w_s$ its water (or CO₂) per kWh.
- **Consumption-based intensity** (imports included, one step): $\omega^{con}_t=\dfrac{G_t\,\omega_t+\sum_j I_{j,t}\,\omega_{j,t}}{G_t+\sum_j I_{j,t}}$, with $G_t$ NYISO generation and $I_{j,t}$ imports from neighbor $j$ at that neighbor's generation-based intensity.
- **Average vs marginal.** An average factor attributes the grid's water and emissions to the data center's electricity. A marginal factor would estimate how they change when the data center changes its use. Only the average is used here.
- **Consumption and withdrawal are kept separate.** Withdrawal can exceed consumption by orders of magnitude (once-through cooling), and most of it returns to the source.

## 3. Data

- **Plant water and CO₂ by fuel:** EIA thermoelectric cooling water data, Jan–Jun 2024 ([EIA](https://www.eia.gov/electricity/data/water/)): monthly generation, water withdrawal and consumption, cooling type and fuel use for each plant. Intensities are generation-weighted by fuel for NY, ISO-NE states and PJM core states. CO₂ uses fuel use × EPA factors (Emission Factors Hub 2025, Table 1: natural gas 53.06, distillate/residual oil 73.96/75.10, coal 95.52 kg CO₂ per MMBtu; biomass excluded as biogenic).
- **Missing water data, by cooling type:** dry-cooled plants use zero cooling water. Once-through plants that report withdrawal but not consumption take zero consumption, as EIA reports for its other once-through plants. NY and ISO-NE gas and oil generation outside the file (EIA-930 total; mostly combustion turbines without cooling) takes zero water. Wet-cooled plants with no data take their cooling type's reported rate (central) or zero (low). **In NY all in-file gas generation then has known water,** so the central and low cases coincide.
- **Reported zero is not physical zero.** Once-through plants that report zero consumption still raise downstream evaporation by warming the river or lake. **High case:** once-through nuclear plants reporting zero take Macknick's once-through median, 1.02 L/kWh (NY nuclear 0.61 → 1.27 L/kWh). Zero-reporting once-through gas plants are not adjusted.
- **No double counting:** no NY generator appears on more than one cooling system. In ISO-NE and PJM, 3–4% of generation comes from generators on two cooling systems; their generation is split between the rows, not repeated.
- **Hourly mix and imports:** EIA-930, Jan–Jun 2024 (BALANCE: generation by fuel; INTERCHANGE: flows between balancing areas), May 13–17 2024. EIA-930's NYISO shares match NYISO's own fuel-mix data within 1.3 percentage points. **Ontario imports** use IESO's hourly output by fuel (nuclear 46%, hydro 32%, gas 16%, wind 6%) at NY per-fuel factors. Hydro-Québec imports are hydro.
- **Hydro, wind, solar:** zero water and CO₂, except hydro consumption in a **high-attribution scenario**: 17 L/kWh (Macknick et al. 2012 pooled median, reservoir evaporation).

| NY fuel (Jan–Jun 2024) | Consumption (L/kWh) | Withdrawal (L/kWh) | CO₂ (kg/kWh) | Generation in file | Dry-cooled |
|---|---:|---:|---:|---:|---:|
| Natural gas | 0.09 | 37 | 0.439 | 68% | 44% |
| Nuclear | 0.61 | 71 | 0 | 100% | 0% |

- **Most NY gas generation uses little cooling water:** 44% is dry-cooled, and 32% is outside the file (combustion turbines). The rest is mostly once-through: high withdrawal, near-zero reported consumption.
- **EIA reports near-zero consumption for NY's once-through nuclear plants** (FitzPatrick, Ginna: 0; Nine Mile Point, which has a tower unit: 1.21 L/kWh). These values are well below the published medians (Macknick: nuclear 1.02–2.54, gas CC 0.78 L/kWh).

## 4. Results (preliminary)

### 4.1 NY grid intensity (May 13–17 2024)

| Basis | Hydro | Consumption (L/kWh) | Withdrawal (L/kWh) | CO₂ (kg/kWh) |
|---|---|---:|---:|---:|
| Generation | 0 | 0.19 | 35 | 0.214 |
| Consumption (imports included) | 0 | 0.24 | 37 | 0.216 |
| Consumption (imports included) | evaporation | 3.84 | 37 | 0.216 |
| Consumption (imports included), high case | 0 | 0.40 | 37 | 0.216 |

NYISO generation: gas 48.7%, nuclear 23.8%, hydro 22.2%, wind 3.2%, other 2.0%. Imports are 10.6% of supply (PJM 67%, Ontario 23%, ISO-NE 7%, Québec 3%). EIA-930 "Other" and "Unknown" fuels are now added together (an earlier version overwrote one with the other). NY's "other" has no plants in the EIA cooling file, so it takes zero water and CO₂.

- **CO₂ check:** EIA's published intensity is 0.225 (generated) and 0.233 kg/kWh (consumed). Ours is 0.214 and 0.216 (−5% and −7%), with an hourly correlation of 0.97. Part of the gap is NY's "other" generation counted at zero CO₂.
- **CHP plants:** their cooling water also serves useful heat, but only their electricity is in the denominator (the EIA file has no heat output). The central case drops the "Industrial CHP" sector (PJM 1.21 TWh at 34.5 L/kWh, mostly the Delaware City refinery at 289 L/kWh consumption; ISO-NE 0.23 TWh at 3.5 L/kWh), as a scope choice rather than a proven correction. Sensitivities: keeping all plants gives NY 0.28 L/kWh and 0.28–0.33 L/kWh IT off-site; dropping every CHP generator gives 0.22 and 0.23–0.26 (withdrawal 35 L/kWh grid, 37–40 L/kWh IT). CO₂ barely moves, and no conclusion changes (`python offsite_accounting.py --chp=none` or `--chp=all`).

![NY intensity](../Offsite_figs/nyis_intensity.png)

### 4.2 Tower-only data center (NYC week, per kWh IT)

| Day | On-site consumption (L) | On-site withdrawal (L) | Off-site consumption (L) | Off-site consumption, hydro evap. (L) | Off-site withdrawal (L) | CO₂ (kg) |
|---|---:|---:|---:|---:|---:|---:|
| 05/13 | 1.11 | 1.48 | 0.26 | 4.18 | 38 | 0.212 |
| 05/14 | 1.19 | 1.58 | 0.25 | 4.33 | 39 | 0.228 |
| 05/15 | 1.13 | 1.51 | 0.27 | 4.21 | 41 | 0.251 |
| 05/16 | 1.16 | 1.55 | 0.28 | 4.18 | 42 | 0.252 |
| 05/17 | 1.24 | 1.66 | 0.25 | 4.12 | 40 | 0.240 |

Off-site values are consumption-based (imports included).

- **Consumption:** off-site is about 0.2 × on-site with hydro at 0 (0.4 × in the high case), or about 3.6 × on-site if hydro evaporation is attributed.
- **Withdrawal:** off-site is about 26 × on-site, from once-through plants. Most of that water is returned.

### 4.3 Wet → dry cooling: break-even grid water intensity

Moving heat from the tower to the dry plant (two-plant model) saves on-site water $\Delta W$ but uses $\Delta E$ more electricity. Total water falls only if the grid's water intensity is below

$$\omega^*=\frac{\Delta W}{\Delta E}$$

With hourly grid factors, the total change is $\Delta W^{total}=-\Delta W+\sum_t\omega_t\,\Delta E_t$.

| Case (two-plant model) | kWh per m³ saved | ω* consumption (L/kWh) | ω* withdrawal (L/kWh) | CO₂ per m³ saved (kg) |
|---|---:|---:|---:|---:|
| Synthetic days, water value $0 → $50/m³ | 60–85 | 11.8–16.5 | 15.7–22.1 | 13–18 |
| NYC days, water value $0 → $50/m³ | 58–64 | 15.7–17.1 | 20.9–22.8 | 13–14 |
| NYC week, tower capacity 75% → 25% | 26–32 | 31–38 | 41–51 | 6–7 |

ω* withdrawal assumes on-site withdrawal = 4/3 × consumption (cycles of concentration 4). CO₂ uses the NY average 0.216 kg/kWh.

**Hourly total-water change, NYC days, water value $0 → $50/m³** (hourly cooling split re-solved; L per m³ of on-site water saved; < 0: total falls):

| Day | Consumption | Consumption, hydro evap. | Withdrawal | CO₂ (kg per m³) |
|---|---:|---:|---:|---:|
| 05/13 | −986 | −745 | +888 | 13 |
| 05/14 | −986 | −747 | +947 | 14 |
| 05/15 | −986 | −774 | +835 | 13 |
| 05/16 | −986 | −765 | +913 | 14 |
| 05/17 | −988 | −765 | +785 | 13 |

**Hourly total-water change, NYC 5 days, tower capacity 75% → 25%** (schedules re-solved; same units):

| Price adder ($/kWh) | Consumption | Consumption, hydro evap. | Withdrawal | CO₂ (kg per m³) |
|---|---:|---:|---:|---:|
| 0 | −993 | −876 | −137 | 7 |
| 0.12 | −992 | −876 | −143 | 7 |
| 0.24 | −994 | −897 | −386 | 6 |

The high case changes consumption by ≤ 10 L per m³.

- **Consumption:** drier cooling lowers total water use with a wide margin. The grid's 0.24 L/kWh (3.9 with hydro evaporation) is far below ω* = 12–38. Each m³ saved on site remains a net saving of 745–995 L.
- **Withdrawal:** the answer depends on how much electricity each m³ saved costs. NY's grid withdraws 37 L/kWh. Operating shifts cost 58–64 kWh per m³ (ω* = 21–23 L/kWh): total withdrawal rises by 785–945 L per m³ saved. A smaller tower costs 26–32 kWh per m³ (ω* = 41–51 L/kWh): it falls by 140–390 L. Most withdrawn water is returned, so consumption is the better measure of depletion.
- **Carbon cost of saving water:** 6–18 kg CO₂ per m³ of tower water saved.

### 4.4 Free cooling (tower-only): average-attributed total water

On-site extra water minus electricity saved × grid intensity, C3, 60% load, in L per kWh of load (< 0: lower total):

| Wet-bulb (°C) | On-site only | + NY grid (hydro 0) | + NY grid (hydro evap.) |
|---:|---:|---:|---:|
| 2 | −0.022 | −0.037 | −0.274 |
| 5 | +0.042 | +0.031 | −0.140 |
| 8 | +0.064 | +0.058 | −0.032 |
| 10 | +0.074 | +0.073 | +0.056 |

- **The NY grid barely changes the free-cooling result**: the lower-total edge moves from 3.0 to 3.5 °C. It reaches 8.7 °C only if hydro evaporation is attributed.

## 5. Findings

1. **Consumption: drier cooling lowers total water in every NY scenario**, by a wide margin (grid 0.24–3.9 L/kWh vs a break-even of ≥ 12), also hour by hour.
2. **Withdrawal is not robust:** total withdrawal rises or falls depending on the electricity cost per m³ saved (grid 37 L/kWh vs a break-even of 16–51): it rises for operating shifts and falls for a smaller tower. Before the data gaps were treated by cooling type, the grid figure was 84 L/kWh.
3. **Data treatment matters more than imports:** dry-cooled and turbine-only gas generation cut NY's gas withdrawal from 146 to 37 L/kWh. Imports change CO₂ and withdrawal by ≤ 4%, but raise consumption by 26% (0.19 → 0.24 L/kWh).
4. **Saving tower water costs carbon:** 6–18 kg CO₂ per m³ at NY's 0.22 kg/kWh, which is within 7% of EIA's published value.

These are average-attribution accounting results. They do not show which plants respond to a change in the data center's load, nor where the water is drawn from.

## 6. Next steps

1. **Marginal factors** for emissions and water (e.g., NREL Cambium for emissions; there is no direct marginal-water equivalent).
2. **Wet plants missing from the file:** check whether any wet-cooled NY or ISO-NE plants are absent from the EIA file (they are assumed zero now), and bound zero-reporting once-through gas plants.
3. **PJM footprint:** map plants to PJM by balancing area instead of by state.
4. **Longer periods:** a full year of EIA-930, and other regions.
5. **Decisions:** only then, test whether pricing off-site water or carbon changes cooling or scheduling choices (optimizer unchanged so far).

Sources: [EIA thermoelectric cooling water data](https://www.eia.gov/electricity/data/water/); [EIA-930](https://www.eia.gov/electricity/gridmonitor/); [IESO generator output by fuel](https://reports-public.ieso.ca/public/GenOutputbyFuelHourly/); [EPA GHG Emission Factors Hub 2025](https://www.epa.gov/climateleadership/ghg-emission-factors-hub); [Macknick et al. 2012](https://iopscience.iop.org/article/10.1088/1748-9326/7/4/045802); [NREL Cambium](https://www.nrel.gov/analysis/cambium.html).
