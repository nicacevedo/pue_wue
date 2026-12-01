# Tower-only cooling: results

Plant: 4 water-cooled chillers, a plate heat exchanger (HX) for free cooling and one wet cooling tower. Boundary: IT power plus chiller, tower-water pump and tower fan (no electrical losses, hall fans, CRAH-water pump or fixed load). Model: *Chiller to Flow to Heat to Power.md*. Code: `cooling_sim.py --tower-only`; figures: `tower_results_figs.py`.

## Key findings

1. **The code matches the model.** C2 reproduces the document's equations, and all 14 balance checks pass on all 10 days.
2. **Weather changes cooling energy in two ways.** From the hot-humid to the mild day, chiller energy falls 68% (4.84 → 1.57 MWh/day) and PUE from 1.140 to 1.066: for this pair of days, about two-thirds from a lower chiller lift and one-third from free cooling.
3. **In our modeled tower, C2's fixed 4 K approach overstates free cooling.** In cold air the tower cannot hold 4 K, so full free cooling needs wet-bulb below ≈ 4 °C (C2: 6.5 °C). The cold day ran on free cooling all day (PUE 1.017); the NYC week never did.
4. **In this plant, free cooling has three outcomes** (60% load, $0.10/kWh, $13.5 per m³ consumed): below ≈ 3 °C it saves electricity and water; from 3 to 9.5 °C it saves electricity but uses more water, and is worth it; from 9.5 to 10.4 °C the electricity saved no longer pays for the extra water; from 10.4 to 12.1 °C it uses more of both. The code uses the HX only when it lowers the hour's cost. Letting the tower run warmer as well (joint control, E7) changes little: at these prices the losing band stays, and daily cost falls < 0.1%.
5. **Dry air drives water use per kWh; heat sets the total.** With wet-bulb fixed at 15 °C, water per kWh rejected doubles (1.09 → 2.22 L/kWh) as the air gets drier, while PUE stays flat; load changes it by only 7% (E6).
6. **C2 agrees with C3 for daily totals** (within 2.4% energy, 1.4% water); C1 (constant COP, no free cooling) is up to 17% high. Water fits W2/W3 agree within 2.2% in NYC but are 11% low on the hot-dry day; W1 is off by up to 36%.
7. **The model choice barely changes cost:** any of the 36 model combinations costs at most 0.44% more than the reference schedule.
8. **IT assumptions matter most:** GPU host power ±8%, network/storage −2/+3%, each cooling assumption ≤ 1.2%. Cycles of concentration change only withdrawal.

**Scope:** all comparisons are against the reference model (P3-W0-C3), on 10 days. The checks show consistency, not accuracy against a real plant. PUE and WUE are for the boundary above.

---

## 1. Setup

| Item | Value |
|---|---|
| IT load | 1.19–1.94 MW (39–40 MWh/day), incl. 7% network and storage; jobs scheduled by exact DP |
| Cooling load | = IT power |
| Capacity | 2.58 MW cooling (1.2 × design peak); 3.04 MW tower |
| Temperatures | CRAH water 12 °C supply, ≤ 18 °C return; tower approach 4 K, range 5 K; HX approach 1.5 K; condenser water ≥ 18 °C |
| Tower target | max(wet-bulb + 4, 18) °C with the chiller only; max(wet-bulb + 4, 10.5) °C with free cooling. Joint option (`--joint-tower`): approach chosen hourly by cost. E7–E8 below used 4–10 K in HX hours only; it now also covers chiller hours, with options 2–10 K (see the note after E7–E8) |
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
| **E7–E8** joint control | E1 sweep and the 10 days, with the tower approach chosen hourly (4–10 K) |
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
| 5 | 1.000 | 0.943 | 0.0 | 7.2 | 10.8 | 18.9 |
| 6.5 | 1.000 | 0.760 | 0.0 | 16.1 | 11.9 | 19.6 |
| 7.5 | 0.833 | 0.625 | 12.5 | 27.2 | 12.7 | 19.6 |
| 10 | 0.417 | 0.292 | 43.6 | 50.7 | 14.7 | 19.6 |
| 12.5 | 0 | 0 | 74.7 | 70.7 | 18.0 | 9.1 |
| 14 | 0 | 0 | 74.7 | 70.8 | 18.0 | 18.0 |
| 20 | 0 | 0 | 104.6 | 99.0 | 24.0 | 7.3 |
| 26 | 0 | 0 | 134.5 | 127.3 | 30.0 | 2.8 |

- **C2:** full free cooling up to 6.5 °C, partial up to 12.5 °C, then the chiller alone. **C3** needs colder air: its tower water is 5.8 K above wet-bulb at 5 °C (fans at full speed), so full free cooling ends at ≈ 4 °C and partial at 12.1 °C. Below ≈ 3 °C the tower easily reaches 10.5 °C and the fan slows.
- **C3's fan power is not monotone:** it rises at 12.5–14 °C to hold 18 °C, then falls in warmer air (2.8 W/kW at 26 °C); C2's fixed 1% of tower heat misses this. C3's compressor power is ≈ 5% lower in chiller mode (part-load curve) and has small staging steps (§8).
- **Evaporation per kWh rejected mostly rises with wet-bulb** (0.95 L/kWh at −2 °C, 1.32 at 26 °C; a small dip where free cooling stops). With free cooling, the colder tower water evaporates 7–10% more per kWh than water held at 18 °C.

## 3. E1b · Free cooling on vs off (C3)

![E1 economizer net](../Tower_Results_figs/E1_economizer_net.png)

| Wet-bulb (°C) | φ | Compressor saved (W/kW) | Extra fan (W/kW) | Net saved (W/kW) | Water change |
|---:|---:|---:|---:|---:|---:|
| −2 | 1.000 | 70.7 | 2.6 | **68.9** | −6.0% |
| 2 | 1.000 | 70.7 | 7.1 | **64.5** | −2.0% |
| 5 | 0.943 | 63.5 | 17.6 | **46.6** | +3.8% |
| 8 | 0.561 | 41.5 | 17.3 | **24.7** | +5.4% |
| 10 | 0.292 | 20.0 | 15.7 | **4.5** | +6.0% |
| 11 | 0.161 | 13.2 | 14.4 | **−1.0** | +5.5% |
| 12 | 0.018 | 1.5 | 11.6 | **−10.1** | +4.8% |

- **The compressor saving scales with φ (≈ 71 W/kW × φ), but above ≈ 3 °C the extra fan power is nearly fixed (14–18 W/kW).** So the net saving reaches zero near 10.4 °C. Water falls below ≈ 3 °C (no compressor heat, slow fan) and rises 4–6% above.
- **Break-even water price at $0.10/kWh:** $206/m³ at 4 °C, $110 at 5 °C, $38 at 8 °C, $6 at 10 °C. The code's hourly rule uses this trade-off. In the NYC week it dropped the 4 free-cooling hours above 10.4 °C (15 remain).

### E1d · When the hourly rule uses the HX

![E1d decision map](../Tower_Results_figs/E1d_hx_decision.png)

| Load (% of capacity) | Full free cooling up to (°C) | HX saves electricity and water up to (°C) | HX used up to (°C) |
|---:|---:|---:|---:|
| 30 | 6.1 | 2.5 | 10.2 |
| 60 | 4.1 | 3.0 | 9.5 |
| 90 | 0.2 | 4.8 | 8.1 |

- **At higher load the HX saves both resources up to warmer weather, but stops paying sooner.** The edge is ragged at 7–12 °C because chiller staging makes compressor power jump. Both modes are feasible everywhere, and the model converges (≤ 0.025 K).

### E7–E8 · Choosing the tower target too (joint control)

![E7 joint control](../Tower_Results_figs/E7_joint.png)

Each hour, the cheapest of: HX off, or HX on with tower approach 4, 5, 6, 7, 8 or 10 K (target max(wet-bulb + approach, 10.5) °C). C3 + W0, 60% load, $0.10/kWh, $13.5/m³ consumed.

| Wet-bulb (°C) | Rule: electricity saved (W/kW) | Rule: water | Joint: approach (K) | Joint: electricity saved | Joint: water | Cost saved vs rule |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 64.5 | −2.0% | 8 | 64.5 | −2.0% | 0% |
| 5 | 46.6 | +3.8% | 6 | 49.3 | +2.7% | 2.2% |
| 8 | 24.7 | +5.4% | 5 | 24.5 | +5.0% | 0.2% |
| 10–12 | 0 (HX off) | 0 | – | 0 (HX off) | 0 | 0% |

- **The losing band is not an artifact of the fixed target:** at 60% load and $13.5/m³, a warmer tower recovers at most 2.1 W/kW at 10.4–12.1 °C, too little to pay for the extra water, so the HX stays off. With lower load or cheaper water the cut-off reaches 10.6–11.8 °C.
- **Joint control helps a little at 3–9 °C**, by running the tower 1–4 K warmer: less fan power and slightly less water. The HX cut-off moves by ≤ 1.8 °C across loads and water prices ($3.5–50/m³), and cost falls ≤ 0.75% on average in HX hours.
- **Over the 10 days (E8) the effect is negligible:** on the mild day −0.38% water and −0.05% cost with the schedule fixed (−0.65% and −0.07% re-optimized); ~0 elsewhere.

**Update: the approach is now also chosen in chiller hours (options 2–10 K, condenser water ≤ 32 °C).** This is the tower fan decision. The results below are for P3-W0-C3, re-optimized, compared with the HX-only joint control above. E7–E8 have not been regenerated.

| Day | Cost | Facility energy | Water consumed |
|---|---:|---:|---:|
| hot-dry | −1.79% | +0.98% | −14.7% |
| shoulder | −0.34% | +0.22% | −3.7% |
| hot-humid | −0.08% | +0.15% | −1.3% |
| mild / cold | −0.01% / 0 | +0.08% / 0 | −0.3% / 0 |
| NYC May 13–17 | −0.18 to −0.37% | −0.18 to +0.03% | −0.3 to −2.5% |

- **The fan setting the optimizer picks.** It picks warmer water (5–10 K approaches) in 52 of 78 chiller hours and 9 of 42 free-cooling hours (synthetic), and in 87 of 105 and 1 of 15 (NYC). Approaches below 4 K (more fan) are never chosen, in any hour, at these prices: the saving in chiller power doesn't pay for the extra fan power and water.
- **What the saving is.** It is mostly water, bought with a little electricity. Less airflow means less evaporation per kWh in dry air.
- **How certain the size is.** Real tower data confirm the direction (water per kWh rises with fan speed). The size in hot, dry air relies on W0's dryness effect at cold-water conditions, which the pilot data cannot test.
- **W4 in the optimizer** (measured-tower water model with fan speed; C3 only).
  - **Water level:** P3-W4-C3 predicts −7.3% (synthetic) / −7.0% (NYC) water vs P3-W0-C3.
  - **Decisions:** regret ≤ 0.01%.
  - **Fan decision:** it chooses colder water than W0 in 61 / 89 of 120 hours, and predicts a water saving of −2.7% / −0.1% instead of −5.3% / −1.2%. Scored with W0, its choices save the same.
  - **Reading:** the fan saving's size is model-dependent; the choices are not costly either way.
  - All 39 combinations: [Results/model_combinations.md](Results/model_combinations.md).
- **Electricity cost vs water trade-off** (normalized weighted sum, λ = 0…1, all 39 combinations): [Results/power_water_tradeoff.md](Results/power_water_tradeoff.md).
  - Scheduling alone moves water by only 0.8–2.1%.
  - The fan decision shifts the whole frontier: up to 6.9% less water.
  - The base water tariff corresponds to λ ≈ 0.83–0.96.

### Intermediate economizer share: exploratory test

We re-optimized the tower-only workload schedule with the economizer off or at 25%, 50%, 75% or 100% of its available free-cooling share. For the synthetic mild and cold days and NYC May 13, the lowest cost was the same as with off-or-maximum control, using both C3/W0 and C3/W3. Three intermediate selections in the NYC case were cost ties, not savings.

This is evidence for those cases, not a general rule. The test fixes the tower target and assumes a bypass can provide partial cooling without modeling valve, flow or heat-exchanger limits. Different equipment or controls may favor an intermediate share. See the [test script](../analysis_plots/economizer_fraction_optimize.py), [W0 results](../analysis_plots/economizer_fraction_optimized.csv) and [W3 results](../analysis_plots/economizer_fraction_optimized_w3.csv).

## 4. E2/E3 · Daily results

![Daily results](../Tower_Results_figs/E2E3_daily.png)

| Day | Wet-bulb mean (range) | PUE | Withdrawal (L/kWh) | Consumption (L/kWh) | Hours: full / partial / chiller | Chiller | Fan | Pump |
|---|---|---:|---:|---:|---|---:|---:|---:|
| hot-humid | 25.0 (23.5–26.5) | 1.140 | 2.05 | 1.54 | 0 / 0 / 24 | 4.84 | 0.15 | 0.49 |
| hot-dry | 19.0 (17.0–21.0) | 1.117 | 2.60 | 1.95 | 0 / 0 / 24 | 3.72 | 0.38 | 0.48 |
| shoulder | 12.0 (10.5–13.5) | 1.093 | 1.82 | 1.37 | 0 / 0 / 24 | 2.81 | 0.37 | 0.47 |
| mild | 8.0 (6.0–10.0) | 1.066 | 1.62 | 1.21 | 0 / 18 / 6 | 1.57 | 0.57 | 0.45 |
| cold | 0.0 (−2.0–2.0) | **1.017** | **1.21** | 0.90 | 24 / 0 / 0 | **0** | 0.23 | 0.44 |
| NYC 05/13 | 10.4 (5.6–14.2) | 1.078 | 1.48 | 1.11 | 0 / 9 / 15 | 2.12 | 0.53 | 0.47 |
| NYC 05/14 | 13.9 (9.0–18.2) | 1.099 | 1.58 | 1.19 | 0 / 6 / 18 | 2.94 | 0.56 | 0.48 |
| NYC 05/15 | 14.4 (13.0–15.7) | 1.102 | 1.51 | 1.13 | 0 / 0 / 24 | 2.94 | 0.60 | 0.47 |
| NYC 05/16 | 14.9 (13.8–16.2) | 1.105 | 1.55 | 1.16 | 0 / 0 / 24 | 3.09 | 0.63 | 0.48 |
| NYC 05/17 | 14.3 (11.3–17.0) | 1.101 | 1.66 | 1.25 | 0 / 0 / 24 | 3.02 | 0.49 | 0.47 |

Energy in MWh/day; IT energy 39.0–40.1 MWh/day; water per kWh of IT.

- **Cooling energy falls from 5.48 (hot-humid) to 2.59 (mild) and 0.67 MWh/day (cold).** The pump stays at ≈ 0.46 MWh/day. The fan is highest (0.5–0.6 MWh) when the tower must run cold: during free cooling, or holding 18 °C at wet-bulb 13–16 °C.
- **The hot-dry day withdraws 27% more water than the hot-humid day**, despite a lower PUE, because drier air evaporates more.
- **On the shoulder day the rule keeps the HX off**, because there it costs more than it saves. In NYC, the day with the most free cooling (05/13) uses 30% less chiller energy than May 15–17.

### E6 · Dryness vs heat (controlled)

![E6 dryness](../Tower_Results_figs/E6_dryness.png)

| Wet-bulb (°C) | Dry − wet (K) | L/kWh rejected | PUE |
|---:|---:|---:|---:|
| 15 | 2 | 1.09 | 1.103 |
| 15 | 10 | 1.60 | 1.103 |
| 15 | 20 | 2.22 | 1.102 |
| 8 | 2 / 10 / 20 | 0.99 / 1.29 / 1.70 | 1.06 / 1.09 / 1.09 |

- **At fixed wet-bulb (15 or 22 °C, chiller only), drier air raises water per kWh rejected 1.7–2× and leaves PUE unchanged.** At 8 °C, PUE rises slightly because the HX switches off in dry air. Load changes it only from 1.30 to 1.21 L/kWh (30% → 100%). So dryness sets water per kWh, and heat sets the total.
- **In dry air the HX's water cost grows:** at 8 °C wet-bulb the rule turns it off once the air is ≥ 9 K drier than its wet-bulb (forced on: 1.55–2.15 L/kWh).

## 5. E3 · NYC week, hourly

![NYC week](../Tower_Results_figs/E3_nyc_week.png)

- **Free cooling only on cool nights and mornings:** 15 h (Mon 00–08, Tue 01–06), wet-bulb 5.6–10.4 °C, φ ≤ 0.80.
- **Cooling power is 72–207 kW, mostly the compressor.** Tower water: 1.4–2.6 m³/h consumed, 1.8–3.5 m³/h withdrawn, highest in the afternoon.

## 6. E4 · Model fidelity

![Model fidelity](../Tower_Results_figs/E4_model_fidelity.png)

| Day | Energy C1 | Energy C2 | Water W1 | Water W2 | Water W3 | Max cost regret |
|---|---:|---:|---:|---:|---:|---:|
| hot-humid | +4.2 | +1.1 | −17.0 | +0.3 | +0.6 | 0.22 |
| hot-dry | +6.4 | +0.5 | −36.2 | −10.9 | −10.5 | 0.21 |
| shoulder | +8.7 | −0.5 | −11.2 | −5.1 | −5.4 | 0.20 |
| mild | +11.5 | −2.4 | −3.2 | −4.1 | −4.2 | 0.25 |
| cold | +16.9 | +0.4 | +25.6 | +3.5 | +4.8 | 0.23 |
| NYC 05/13 | +10.2 | −1.0 | +7.9 | +1.4 | +0.9 | 0.44 |
| NYC 05/14 | +8.1 | −0.6 | +2.7 | +0.4 | −0.2 | 0.41 |
| NYC 05/15 | +7.8 | −0.2 | +7.7 | +2.2 | +1.6 | 0.40 |
| NYC 05/16 | +7.6 | −0.3 | +5.4 | +1.7 | +1.0 | 0.36 |
| NYC 05/17 | +8.0 | −0.1 | −1.8 | −1.3 | −2.0 | 0.43 |

% vs the reference. Regret: extra cost of a model's schedule, scored with the reference (worst of the 36 combinations).

- **C1 is 4–17% high,** more in cool weather: its rated COP ignores the warmer 10 °C evaporating temperature, and it has no free cooling. Its water is 4–18% high. **C2 is within 2.4% on energy** (worst on the mild day: too much free cooling, too little fan) **and 1.4% on water** (shoulder day).
- **The water fits fail in dry air** (W2/W3 −11% on the hot-dry day; W1 −36%) and are within 2.2% (W2/W3) in NYC weather.
- **Regret ≤ 0.44%:** with tower-only cooling only job timing is decided, so model errors cost little.

## 7. E5 · Sensitivity

![Sensitivity](../Tower_Results_figs/E5_sensitivity.png)

| Scenario | Facility energy | Water withdrawn |
|---|---|---|
| GPU host power 1.3 → 1.7 × GPU (plant resized; plant fixed: same within 0.4%) | −8.2 → +8.3% | −8.2 → +8.2% |
| Network + storage 5% → 10% (base 7%) | −1.9 → +2.8% | −1.9 → +2.8% |
| Cycles of concentration 6 / 3 (base 4) | 0% | −10.0 / +12.5% |
| Chiller COP ±10% | −0.6 / +0.7% (max ±1.2) | −0.6 / +0.7% |
| Tower fan always at full speed | +0.4% (max +1.2) | +3.0% (max +9.1, hot-dry) |
| Pump pressure ∝ flow² / minimum flow 40% | −0.7% / 0% | −0.7% / 0% |

Means over 10 days; max over single days. Water consumed changes like withdrawal, except for cycles of concentration (0%).

- **IT assumptions dominate**, since energy and water scale with IT power. **Each cooling assumption moves energy ≤ 1.2%**; fan control matters for water.
- **Minimum flow never binds** here (load ≥ 44% of capacity).

## 8. Verification and theory

- **`test_tower_modes.py` passes:** C2 matches the closed form ($\beta$ = 1.01036, error < 10⁻⁹), and its compressor power is continuous and nondecreasing in wet-bulb. C3 balances heat, keeps 0 ≤ φ ≤ 1, converges (< 0.05 K) and keeps tower water above wet-bulb (≥ 18 °C with the chiller only).
- **All 14 checks pass on all 10 days:** heat, flow, water and power balances close (≤ 4·10⁻¹⁶); convergence and range checks pass (water use 0.5–2.5 L per kWh rejected). The interpolated tower table matches direct Braun calculations within 0.9% (5 off-grid points).

C2 has properties that hold by construction; C3 breaks most of them:

| C2 property (fixed weather, flows above minimum) | C3 | Evidence |
|---|---|---|
| Constant energy and water per extra kW of IT | No: chiller staging causes steps | E1 |
| Compressor power never falls as wet-bulb rises | No: drops 10% at 7.8 °C and 8% at 10.9 °C, when one more chiller stages on (monotone without free cooling) | E1 |
| Tower fan ∝ tower heat | No: not monotone in weather | E1 |
| More free cooling never raises electricity | No: net loss at 10.4–12.1 °C | E1b |

- **Free-cooling rule:** with both modes feasible, use the HX if it saves electricity and water (≤ 3 °C). Don't if it costs both (10.4–12.1 °C). In between, use it if the electricity saved × electricity price > extra water × water price.
- **The water formulas in the model doc apply to W1–W3 only** (W0 is not linear in heat). **The regret result is empirical**, not a proven bound.

## 9. Plausibility (not validation)

| Quantity | Model | Comparison |
|---|---|---|
| PUE | 1.02–1.14 | Simplified boundary: not comparable to industry PUE |
| Water | 1.2–2.6 L/kWh IT withdrawn; 0.90–1.76 L/kWh rejected | No benchmark with the same boundary. Evaporation is below the 1.48 latent-only value in cold air and above it in dry air, as expected |
| Equipment | Chiller COP ≈ 13 at the 25 °C floor; fan power falls in warm air | COP is above typical ratings (0.35–0.55 kW/ton). The fan follows the fixed-approach control. Both need equipment curves |

## 10. Limitations and next steps

| Limitation | Next step |
|---|---|
| Joint HX + tower-target control tested (E7–E8): small gains with these equipment curves | Re-test with manufacturer chiller and tower curves |
| Chiller COP, part-load and tower curves are assumed (tower sized at a 4 K approach at 24 °C) | Fit to manufacturer or metered data; vary tower size |
| One aggregate tower flow; no HX capacity, freeze or head-pressure limits (cold day down to −2 °C) | Add branch flows and cold-weather limits |
| No real winter data; synthetic loads; one site, 10 days | Real annual traces |
| Simplified boundary (no electrical losses, hall fans, CRAH-water pump) | Add them as extensions |

---

**Off-site water and emissions** (at the power plants that supply the electricity): see *Electricity-Related Off-site Water Use and Emissions.md*.
