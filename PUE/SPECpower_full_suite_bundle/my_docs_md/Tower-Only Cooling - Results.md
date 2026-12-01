# Tower-only cooling: results

Plant: 4 water-cooled chillers, a plate heat exchanger (HX) for free cooling and one wet cooling tower. ==**(Updated Nov 27, 2026)**== All numbers below use the corrected reference: manufacturer chiller curves (variable-speed centrifugal, EnergyPlus), least-power staging, temperature-dependent chiller capacity and a hard 32 °C condenser-water limit (*Robustness - Results.md* §1–3; previous numbers in `archive/before_reference_fix_2026-11-27/`). Boundary: IT power plus chiller, tower-water pump and tower fan (no electrical losses, hall fans, CRAH-water pump or fixed load). Model: *Chiller to Flow to Heat to Power.md*. Code: `cooling_sim.py --tower-only`; figures: `tower_results_figs.py`.

## Key findings

1. **The code matches the model.** C2 reproduces the document's equations, and all 14 balance checks pass on all 10 days.
2. **Weather changes cooling energy in two ways.** From the hot-humid to the mild day, chiller energy falls 60% (4.78 → 1.91 MWh/day) and PUE from 1.139 to 1.075: for this pair of days, about half from a lower chiller lift (4.78 → 3.41 MWh with the HX off) and half from free cooling (3.41 → 1.91).
3. **In our modeled tower, C2's fixed 4 K approach overstates free cooling.** In cold air the tower cannot hold 4 K, so full free cooling needs wet-bulb below ≈ 4 °C (C2: 6.5 °C). The cold day ran on free cooling all day (PUE 1.017); the NYC week never did.
4. **In this plant, free cooling has three outcomes** (60% load, $0.10/kWh, $13.5 per m³ consumed): below ≈ 4 °C it saves electricity and water; from 4 to 10.2 °C it saves electricity but uses more water, and is worth it; from 10.2 to 11.1 °C the electricity saved no longer pays for the extra water; from 11.1 to 12.1 °C it uses more of both. The code uses the HX only when it lowers the hour's cost. Letting the tower run warmer as well (joint control, E7) does not remove the losing band (a warmer tower recovers ≤ 0.4 W/kW there).
5. **Dry air drives water use per kWh; heat sets the total.** With wet-bulb fixed at 15 °C, water per kWh rejected doubles (1.09 → 2.22 L/kWh) as the air gets drier, while PUE stays flat; load changes it by only 7% (E6).
6. **C2 agrees with C3 for daily totals** (within 3.2% energy, 1.4% water; it is now mostly low, because its Carnot-scaled COP is optimistic at low lift); C1 (constant COP, no free cooling) is up to 17% high. Water fits W2/W3 agree within 2.4% in NYC but are 11% low on the hot-dry day; W1 is off by up to 36%.
7. **The model choice barely changes cost:** any of the 36 model combinations costs at most 0.53% more than the reference schedule.
8. **IT assumptions matter most:** GPU host power ±8%, network/storage −2/+3%, each cooling assumption ≤ 1.2%. Cycles of concentration change only withdrawal.

**Scope:** all comparisons are against the reference model (P3-W0-C3), on 10 days. The checks show consistency, not accuracy against a real plant. PUE and WUE are for the boundary above.

---

## 1. Setup

| Item | Value |
|---|---|
| IT load | 1.19–1.94 MW (39–40 MWh/day), incl. 7% network and storage; jobs scheduled by exact DP |
| Cooling load | = IT power |
| Capacity | 2.58 MW cooling (1.2 × design peak); 3.04 MW tower |
| Temperatures | CRAH water 12 °C supply, ≤ 18 °C return; tower approach 4 K, range 5 K; HX approach 1.5 K; condenser water 18–32 °C (hard limits) |
| Chillers (C3) | 4 × variable-speed centrifugal, EnergyPlus curves (Trane CVHE), rated COP 6.1; least-power staging; capacity derates with condenser water |
| Tower target | max(wet-bulb + 4, 18) °C with the chiller only; max(wet-bulb + 4, 10.5) °C with free cooling. Joint option (`--joint-tower`): approach chosen hourly by cost from 2–10 K, in HX and chiller hours (E7–E8) |
| Free-cooled share | φ = share of the load removed by the HX. C2: $\phi=\mathrm{clip}\big((12.5-T_{wb})/6,\,0,\,1\big)$; C3: same with the Braun tower water. The HX runs only if it lowers the hour's electricity + water cost |
| Pump | 150 kPa; hydraulic efficiency 0.70, motor 0.93; minimum flow 30% |
| Water | Cycles of concentration 4, no drift; withdrawal = tower makeup |
| Models | **C1** constant COP · **C2** document model · **C3** reference (Braun tower, chiller staging and part load) · **W0** Braun water (reference) · **W1–W3** USGS fits |

| Experiment            | Inputs                                                                           |
| --------------------- | -------------------------------------------------------------------------------- |
| **E1** wet-bulb sweep | Load 1551 kW (60% of capacity), wet-bulb −2 to 28 °C, dry-bulb = wet-bulb + 5 °C |
| **E1d** decision map  | Load 30–100%, wet-bulb −2 to 16 °C                                               |
| **E2** synthetic days | hot-humid, hot-dry, shoulder, mild, cold                                         |
| **E6** dryness test | Load 60%, wet-bulb fixed at 8 / 15 / 22 °C, dry-bulb + 1 to + 20 K; load 30–100% |
| **E7–E8** joint control | E1 sweep and the 10 days, with the tower approach chosen hourly (2–10 K, all hours) |
| **E3** real week      | NYC, May 13–17 2024                                                              |
| **E4** model fidelity | E2 + E3, 36 model combinations                                                   |
| **E5** sensitivity    | E2 + E3, 13 scenarios                                                            |
|                       |                                                                                  |

Run: `python cooling_sim.py --tower-only`, `python cooling_sim.py --real --tower-only`, `python test_tower_modes.py`, `python tower_results_figs.py` (conda env `data-center-jupyter`).

---

## 2. E1 · Operating regimes at fixed load

![E1 regimes](../Tower_Results_figs/E1_regimes.png)

| Wet-bulb (°C) | φ C2 | φ C3 | Compressor C2 (W/kW) | Compressor C3 (W/kW) | Tower water C3 (°C) | Fan C3 (W/kW) |
|---:|---:|---:|---:|---:|---:|---:|
| −2 | 1.000 | 1.000 | 0.0 | 0.0 | 10.5 | 3.1 |
| 5 | 1.000 | 0.944 | 0.0 | 6.7 | 10.8 | 18.9 |
| 6.5 | 1.000 | 0.756 | 0.0 | 20.9 | 12.0 | 19.6 |
| 7.5 | 0.833 | 0.622 | 12.5 | 31.4 | 12.8 | 19.6 |
| 10 | 0.417 | 0.286 | 43.6 | 59.2 | 14.8 | 19.6 |
| 12.5 | 0 | 0 | 74.7 | 85.8 | 18.0 | 9.5 |
| 14 | 0 | 0 | 74.7 | 85.9 | 18.0 | 18.8 |
| 20 | 0 | 0 | 104.6 | 102.7 | 24.0 | 7.4 |
| 26 | 0 | 0 | 134.5 | 123.7 | 30.0 | 2.8 |

- **C2:** full free cooling up to 6.5 °C, partial up to 12.5 °C, then the chiller alone. **C3** needs colder air: its tower water is 5.8 K above wet-bulb at 5 °C (fans at full speed), so full free cooling ends at ≈ 4 °C and partial at 12.1 °C. Below ≈ 3 °C the tower easily reaches 10.5 °C and the fan slows.
- **C3's fan power is not monotone:** it rises at 12.5–14 °C to hold 18 °C, then falls in warmer air (2.8 W/kW at 26 °C); C2's fixed 1% of tower heat misses this. **C3's compressor power responds less to lift than C2's:** 15% higher at the 18 °C condenser floor (real chillers gain less from low lift than the Carnot ratio says) and 8% lower at 26 °C. It no longer has staging steps (least-power staging, §8).
- **Evaporation per kWh rejected mostly rises with wet-bulb** (0.95 L/kWh at −2 °C, 1.32 at 26 °C; a small dip where free cooling stops). With free cooling, the colder tower water evaporates 7–10% more per kWh than water held at 18 °C.

## 3. E1b · Free cooling on vs off (C3)

![E1 economizer net](../Tower_Results_figs/E1_economizer_net.png)

| Wet-bulb (°C) | φ | Compressor saved (W/kW) | Extra fan (W/kW) | Net saved (W/kW) | Water change |
|---:|---:|---:|---:|---:|---:|
| −2 | 1.000 | 85.8 | 2.6 | **84.2** | −7.3% |
| 2 | 1.000 | 85.8 | 7.0 | **79.8** | −3.4% |
| 5 | 0.944 | 79.1 | 17.5 | **62.5** | +2.3% |
| 8 | 0.555 | 48.5 | 17.2 | **31.9** | +4.6% |
| 10 | 0.286 | 26.6 | 15.6 | **11.3** | +5.2% |
| 11 | 0.151 | 14.7 | 14.1 | **0.7** | +5.1% |
| 12 | 0.010 | 1.0 | 11.6 | **−10.5** | +4.6% |

- **The compressor saving scales with φ (≈ 86 W/kW × φ, was 71 with the Carnot-scaled chiller), but above ≈ 3 °C the extra fan power is nearly fixed (14–18 W/kW).** So the net saving reaches zero near 11.1 °C (was 10.4). Water falls below ≈ 4.0 °C (no compressor heat, slow fan) and rises 2–5% above.
- **Break-even water price at $0.10/kWh:** unbounded at the 4.0 °C crossover, $242/m³ at 5 °C, $57 at 8 °C, $17 at 10 °C (was $110 / 38 / 6 at 5 / 8 / 10 °C). The code's hourly rule uses this trade-off. In the NYC week the HX could help in 21 hours; the rule dropped the 6 at 10.7–11.4 °C (15 remain).

### E1d · When the hourly rule uses the HX

![E1d decision map](../Tower_Results_figs/E1d_hx_decision.png)

| Load (% of capacity) | Full free cooling up to (°C) | HX saves electricity and water up to (°C) | HX used up to (°C) |
|---:|---:|---:|---:|
| 30 | 6.1 | 3.3 | 11.0 |
| 60 | 4.1 | 3.9 | 10.2 |
| 90 | 0.2 | 6.7 | 8.3 |

- **At higher load the HX saves both resources up to warmer weather, but stops paying sooner.** With least-power staging the edge is no longer ragged (the earlier 7–12 °C steps came from sequential staging). Both modes are feasible everywhere, and the model converges (≤ 0.002 K).

### E7–E8 · Choosing the tower target too (joint control)

![E7 joint control](../Tower_Results_figs/E7_joint.png)

Each hour, the cheapest of: HX off or on, each at tower approach 2, 3, 4, 5, 6, 7, 8 or 10 K (target max(wet-bulb + approach, 18 °C) with the chiller only, 10.5 °C with free cooling). This is the tower fan decision. C3 + W0, 60% load, $0.10/kWh, $13.5/m³ consumed.

| Wet-bulb (°C) | Rule: electricity saved (W/kW) | Rule: water | Joint: approach (K) | Joint: electricity saved | Joint: water | Cost saved vs rule |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 79.8 | −3.4% | 8 | 79.8 | −3.4% | 0% |
| 5 | 62.5 | +2.3% | 6 | 62.4 | +1.5% | 0.52% |
| 8 | 31.9 | +4.6% | 5 | 31.7 | +4.2% | 0.16% |
| 10 | 11.3 | +5.2% | 5 | 10.5 | +4.6% | 0.08% |
| 11–12 | 0 (HX off) | 0 | – | 0 (HX off) | 0 | 0% |

- **The losing band is not an artifact of the fixed target:** at 11.1–12.1 °C a warmer tower recovers at most 0.4 W/kW, so the HX stays off.
- **Joint control helps a little in free-cooling hours**, by running the tower 1–4 K warmer (less fan, slightly less water): cost falls ≤ 0.66% on average over HX hours, across loads and water prices ($3.5–50/m³); the HX cut-off moves by ≤ 2.1 °C.
- **In chiller hours it is the larger lever** (E8, re-optimized, vs the 4 K rule):

| Day | Cost | Facility energy | Water consumed |
|---|---:|---:|---:|
| hot-dry | −2.30% | +0.70% | −16.9% |
| shoulder | −0.65% | +0.01% | −5.2% |
| hot-humid | −0.10% | +0.21% | −1.8% |
| mild / cold | −0.06% / 0 | +0.05% / 0 | −0.8% / 0 |
| NYC May 13–17 | −0.36 to −0.66% | −0.47 to −0.08% | −0.5 to −3.4% |

- **The fan setting the optimizer picks.** It picks warmer water (5–10 K approaches) in 70 of 75 chiller hours and 1 of 45 free-cooling hours (synthetic), and in 98 of 105 and 0 of 15 (NYC). Approaches below 4 K (more fan) are never chosen at these prices: the saving in chiller power does not pay for the extra fan power and water.
- **What the saving is.** It is mostly water, bought with a little electricity (synthetic days) or with none (NYC, where electricity also falls). Less airflow means less evaporation per kWh in dry air. Over all days: water −6.2% (synthetic) / −1.7% (NYC), cost −0.66% / −0.46% (was −5.3% / −1.2% water with the previous chiller model).
- **How certain the size is.** Real tower data confirm the direction (water per kWh rises with fan speed). The size in hot, dry air relies on W0's dryness effect at cold-water conditions, which the pilot data cannot test.
- **W4 in the optimizer** (measured-tower water model with fan speed; C3 only).
  - **Water level:** P3-W4-C3 predicts −7.2% (synthetic) / −7.0% (NYC) water vs P3-W0-C3.
  - **Decisions:** regret ≤ 0.01%.
  - **Fan decision:** it chooses colder water than W0 in 58 / 99 of 120 hours, and predicts a water saving of −3.4% / +0.3% instead of −6.2% / −1.7%. Scored with W0, its choices save the same (−6.2% / −1.6%).
  - **Reading:** the fan saving's size is model-dependent; the choices are not costly either way.
  - All 39 combinations: [Results/model_combinations.md](Results/model_combinations.md).
- **Electricity cost vs water trade-off** (normalized weighted sum, λ = 0…1, all 39 combinations): [Results/power_water_tradeoff.md](Results/power_water_tradeoff.md).
  - Scheduling alone moves water by only 0.9–2.2%.
  - The fan decision shifts the whole frontier: up to 7.2% less water.
  - The base water tariff corresponds to λ ≈ 0.82–0.96.

### Intermediate economizer share: exploratory test

We re-optimized the tower-only workload schedule with the economizer off or at 25%, 50%, 75% or 100% of its available free-cooling share. For the synthetic mild and cold days and NYC May 13, the lowest cost was the same as with off-or-maximum control, using both C3/W0 and C3/W3. Three intermediate selections in the NYC case were cost ties, not savings. (Re-run with the corrected reference: same result.)

This is evidence for those cases, not a general rule. The test fixes the tower target and assumes a bypass can provide partial cooling without modeling valve, flow or heat-exchanger limits. Different equipment or controls may favor an intermediate share. See the [test script](../analysis_plots/economizer_fraction_optimize.py), [W0 results](../analysis_plots/economizer_fraction_optimized_w0.csv) and [W3 results](../analysis_plots/economizer_fraction_optimized_w3.csv).

## 4. E2/E3 · Daily results

![Daily results](../Tower_Results_figs/E2E3_daily.png)

| Day | Wet-bulb mean (range) | PUE | Withdrawal (L/kWh) | Consumption (L/kWh) | Hours: full / partial / chiller | Chiller | Fan | Pump |
|---|---|---:|---:|---:|---|---:|---:|---:|
| hot-humid | 25.0 (23.5–26.5) | 1.139 | 2.05 | 1.53 | 0 / 0 / 24 | 4.78 | 0.15 | 0.49 |
| hot-dry | 19.0 (17.0–21.0) | 1.124 | 2.61 | 1.96 | 0 / 0 / 24 | 3.97 | 0.38 | 0.48 |
| shoulder | 12.0 (10.5–13.5) | 1.109 | 1.85 | 1.39 | 0 / 3 / 21 | 3.33 | 0.45 | 0.47 |
| mild | 8.0 (6.0–10.0) | 1.075 | 1.63 | 1.22 | 0 / 18 / 6 | 1.91 | 0.57 | 0.46 |
| cold | 0.0 (−2.0–2.0) | **1.017** | **1.21** | 0.90 | 24 / 0 / 0 | **0** | 0.23 | 0.44 |
| NYC 05/13 | 10.4 (5.6–14.2) | 1.091 | 1.49 | 1.12 | 0 / 9 / 15 | 2.59 | 0.54 | 0.47 |
| NYC 05/14 | 13.9 (9.0–18.2) | 1.111 | 1.60 | 1.20 | 0 / 6 / 18 | 3.41 | 0.56 | 0.48 |
| NYC 05/15 | 14.4 (13.0–15.7) | 1.117 | 1.53 | 1.15 | 0 / 0 / 24 | 3.48 | 0.60 | 0.47 |
| NYC 05/16 | 14.9 (13.8–16.2) | 1.119 | 1.57 | 1.18 | 0 / 0 / 24 | 3.63 | 0.64 | 0.49 |
| NYC 05/17 | 14.3 (11.3–17.0) | 1.115 | 1.68 | 1.26 | 0 / 0 / 24 | 3.54 | 0.50 | 0.48 |

Energy in MWh/day; IT energy 39.0–40.0 MWh/day; water per kWh of IT.

- **Cooling energy falls from 5.42 (hot-humid) to 2.94 (mild) and 0.67 MWh/day (cold).** The pump stays at ≈ 0.47 MWh/day. The fan is highest (0.5–0.6 MWh) when the tower must run cold: during free cooling, or holding 18 °C at wet-bulb 13–16 °C.
- **The hot-dry day withdraws 28% more water than the hot-humid day**, despite a lower PUE, because drier air evaporates more.
- **On the shoulder day the rule uses the HX in only 3 of 24 hours**; in the others it costs more than it saves. In NYC, the day with the most free cooling (05/13) uses 27% less chiller energy than May 15–17.

### E6 · Dryness vs heat (controlled)

![E6 dryness](../Tower_Results_figs/E6_dryness.png)

| Wet-bulb (°C) | Dry − wet (K) | L/kWh rejected | PUE |
|---:|---:|---:|---:|
| 15 | 2 | 1.09 | 1.117 |
| 15 | 10 | 1.60 | 1.116 |
| 15 | 20 | 2.22 | 1.116 |
| 8 | 2 / 10 / 20 | 0.99 / 1.55 / 1.70 | 1.07 / 1.07 / 1.10 |

- **At fixed wet-bulb (15 or 22 °C, chiller only), drier air raises water per kWh rejected 1.7–2× and leaves PUE unchanged.** At 8 °C, PUE rises slightly because the HX switches off in dry air. Load changes it only from 1.30 to 1.21 L/kWh (30% → 100%). So dryness sets water per kWh, and heat sets the total.
- **In dry air the HX's water cost grows:** at 8 °C wet-bulb the rule keeps it on at 10 K drier than the wet-bulb but turns it off at 20 K (forced on there: 2.14 L/kWh vs 1.70 off). The compressor saving is larger with the real chiller curve, so the HX now stays on into drier air than before (cut-off was ≈ 9 K).

## 5. E3 · NYC week, hourly

![NYC week](../Tower_Results_figs/E3_nyc_week.png)

- **Free cooling only on cool nights and mornings:** 15 h (Mon 00–08, Tue 01–06), wet-bulb 5.6–10.4 °C, φ ≤ 0.80.
- **Cooling power is 77–233 kW, mostly the compressor.** Tower water: 1.3–2.7 m³/h consumed, 1.8–3.6 m³/h withdrawn, highest in the afternoon.

## 6. E4 · Model fidelity

![Model fidelity](../Tower_Results_figs/E4_model_fidelity.png)

| Day | Energy C1 | Energy C2 | Water W1 | Water W2 | Water W3 | Max cost regret |
|---|---:|---:|---:|---:|---:|---:|
| hot-humid | +4.4 | +1.3 | −17.0 | +0.4 | +0.6 | 0.24 |
| hot-dry | +5.8 | −0.1 | −36.1 | −11.0 | −10.5 | 0.23 |
| shoulder | +7.2 | −1.8 | −11.5 | −5.5 | −5.6 | 0.23 |
| mild | +10.5 | −3.2 | −3.2 | −4.1 | −4.2 | 0.22 |
| cold | +16.9 | +0.4 | +25.6 | +3.5 | +4.8 | 0.23 |
| NYC 05/13 | +9.0 | −2.1 | +7.8 | +1.4 | +0.9 | 0.41 |
| NYC 05/14 | +7.0 | −1.7 | +2.7 | +0.4 | −0.2 | 0.48 |
| NYC 05/15 | +6.5 | −1.4 | +7.8 | +2.4 | +1.6 | 0.53 |
| NYC 05/16 | +6.2 | −1.5 | +5.4 | +1.7 | +1.0 | 0.38 |
| NYC 05/17 | +6.6 | −1.3 | −1.7 | −1.2 | −1.9 | 0.48 |

% vs the reference. Regret: extra cost of a model's schedule, scored with the reference (worst of the 36 combinations).

- **C1 is 4–17% high,** more in cool weather: its rated COP ignores the warmer 10 °C evaporating temperature, and it has no free cooling. Its water is 4–18% high. **C2 is within 3.2% on energy** (worst on the mild day: too much free cooling, too little fan, and a Carnot-scaled COP that is optimistic at low lift) **and 1.4% on water** (NYC 05/13).
- **The water fits fail in dry air** (W2/W3 −11% on the hot-dry day; W1 −36%) and are within 2.4% (W2/W3) in NYC weather.
- **Regret ≤ 0.53%:** with tower-only cooling only job timing is decided, so model errors cost little.

## 7. E5 · Sensitivity

![Sensitivity](../Tower_Results_figs/E5_sensitivity.png)

| Scenario | Facility energy | Water withdrawn |
|---|---|---|
| GPU host power 1.3 → 1.7 × GPU (plant resized; plant fixed: same within 0.4%) | −8.2 → +8.3% | −8.2 → +8.2% |
| Network + storage 5% → 10% (base 7%) | −1.9 → +2.8% | −1.9 → +2.8% |
| Cycles of concentration 6 / 3 (base 4) | 0% | −10.0 / +12.5% |
| Chiller COP ±10% | −0.6 / +0.8% (max ±1.2) | −0.7 / +0.9% |
| Tower fan always at full speed | +0.4% (max +1.2) | +2.9% (max +9.1, hot-dry) |
| Pump pressure ∝ flow² / minimum flow 40% | −0.7% / 0% | −0.7% / 0% |

Means over 10 days; max over single days. Water consumed changes like withdrawal, except for cycles of concentration (0%).

- **IT assumptions dominate**, since energy and water scale with IT power. **Each cooling assumption moves energy ≤ 1.2%**; fan control matters for water.
- **Minimum flow never binds** here (load ≥ 44% of capacity).

## 8. Verification and theory

- **`test_tower_modes.py` passes:** C2 matches the closed form ($\beta$ = 1.01036, error < 10⁻⁹), and its compressor power is continuous and nondecreasing in wet-bulb. C3 balances heat, keeps 0 ≤ φ ≤ 1, converges (< 0.05 K) and keeps tower water above wet-bulb (≥ 18 °C with the chiller only). New checks for the chiller curves: rated COP 6.1 reproduced at the AHRI point, least-power staging never above sequential staging, compressor power continuous and nondecreasing in load, capacity derates above design, water above 32 °C is infeasible, HX head raises pump power only in free-cooling hours.
- **All 14 checks pass on all 10 days:** heat, flow, water and power balances close (≤ 4·10⁻¹⁶); convergence and range checks pass (water use 0.5–2.5 L per kWh rejected). Convergence over every option the optimizer evaluates (not only the chosen ones): ≤ 0.0002 K. The interpolated tower table matches direct Braun calculations within 0.9% (5 off-grid points).

C2 has properties that hold by construction; C3 breaks most of them:

| C2 property (fixed weather, flows above minimum) | C3 | Evidence |
|---|---|---|
| Constant energy and water per extra kW of IT | No: part-load curve and staging (kinks, no jumps) | E1 |
| Compressor power never falls as wet-bulb rises | Yes, now (the 8–10% drops at 7.8 and 10.9 °C came from sequential staging; least-power staging removed them) | E1 |
| Tower fan ∝ tower heat | No: not monotone in weather | E1 |
| More free cooling never raises electricity | No: net loss at 11.1–12.1 °C | E1b |

- **Free-cooling rule:** with both modes feasible, use the HX if it saves electricity and water (≤ 4 °C). Don't if it costs both (11.1–12.1 °C). In between, use it if the electricity saved × electricity price > extra water × water price.
- **The water formulas in the model doc apply to W1–W3 only** (W0 is not linear in heat). **The regret result is empirical**, not a proven bound.

## 9. Plausibility (not validation)

| Quantity | Model | Comparison |
|---|---|---|
| PUE | 1.02–1.14 | Simplified boundary: not comparable to industry PUE |
| Water | 1.2–2.6 L/kWh IT withdrawn; 0.90–1.76 L/kWh rejected | No benchmark with the same boundary. Evaporation is below the 1.48 latent-only value in cold air and above it in dry air, as expected |
| Equipment | Chiller: manufacturer curve, full-load COP 9.5 / 7.7 / 6.6 at 18 / 25 / 31 °C condenser water (≈ 12 at best part load, 18 °C); fan power falls in warm air | Within −8% to +6% of the median of 160 EnergyPlus chillers (9.0 / 7.7 / 7.2), inside their interquartile range at 18 and 25 °C, just below it at 31 °C. The fan follows the fixed-approach control; the tower still needs equipment data |

## 10. Limitations and next steps

| Limitation | Next step |
|---|---|
| Joint HX + tower-target control re-tested with manufacturer chiller curves (E7–E8): small in HX hours, larger in chiller hours (water) | Re-test with a measured tower curve |
| Chiller: manufacturer curves (two machines tested, *Robustness - Results.md*). Tower curve still assumed (sized at a 4 K approach at 24 °C) | Fit the tower to manufacturer or metered data; vary tower size |
| One aggregate tower flow; HX pumping only as a 0–70 kPa sensitivity (it moves the free-cooling cut-off by ≤ 0.6 K); no freeze limits (cold day down to −2 °C) | Add branch flows and cold-weather limits if partial free cooling becomes a headline result |
| No real winter data; synthetic loads; one site, 10 days | Real annual traces |
| Simplified boundary (no electrical losses, hall fans, CRAH-water pump) | Add them as extensions |

---

**Off-site water and emissions** (at the power plants that supply the electricity): see *Electricity-Related Off-site Water Use and Emissions.md*.
