# Robustness: corrected reference and stress tests

**Question.** Do the main findings come from the physics, or from one assumed reference (P3-W0-C3) at one tight set of limits? This document (1) corrects the reference where the earlier reviews found it was weak, (2) re-runs every experiment, and (3) stress-tests the conclusions against the reference (one assumption and several at once), the limits, the decision grid and a hard water budget, and (4) tests safety margins on days they were not chosen on. (5) It explains each failure on one diagram: error in the predicted slack vs planned headroom.

The reference is **physics-informed, equipment-calibrated and numerically verified**. It is not validated against measured data from this facility, so every conclusion is relative to the simulated reference configurations.

Code: `cooling_sim.py` (model), `robustness_experiments.py` (R1–R10), `robustness_figs.py` (figures, tables). Tables: [Robustness_figs/robustness_tables.md](../Robustness_figs/robustness_tables.md). Snapshots: `archive/before_reference_fix_2026-11-27/` (before the chiller correction), `archive/before_cycling_2026-11-27/` (before chiller cycling and the R8c–R10 diagnostics).

## Key findings

1. **The reference chiller was too efficient at low lift, and its staging rule was wrong.** With EnergyPlus equipment curves (manufacturer data for the water-cooled chillers, the ASHRAE 90.1 baseline curve for the air-cooled ones; same rated COP), full-load COP at the 18 °C condenser floor is 9.5, not 13.4. Least-power staging removes the 8–10% power drops that sequential staging produced. Below its minimum part-load ratio a chiller now cycles, as in EnergyPlus. Totals move little (PUE changes by 0 to +0.04), but the model is now physically plausible, and every test passes. Read as *planning* models against the corrected reference, the old C3 breaks the power limit on 4 of 10 days (section 1.1): the Carnot COP, not the staging, is what mattered.
2. **The free-cooling findings survive, the electricity reversal in a narrower band.** Free cooling still raises total cooling electricity just below its limit (11.1–12.05 °C, was 10.4–12.1 °C). Above 4.0 °C it still uses more water: at 8 °C rejected heat falls 4.5% but water per unit of heat rises 9.5%. 70 kPa of plate-HX pumping moves the electricity reversal back by 0.55 K. Holding the chiller curves at their fitted chilled-water range lowers COP by 6–8% and moves no breakpoint.
3. **Among feasible plans and the references tested, the ranking of models is stable; feasibility is not.** Across 11 one-at-a-time and 24 combined reference configurations, the cost ranking of the 39 combinations agrees with the base one (Spearman 0.96–1.00 over all plans; 0.91–1.00 over plans feasible under both references; per-day relative regret within the same decision problem). Within the tested ranges, feasibility is dominated by IT power: GPU power +5% breaks 344–361 of 390 plans, +10% all of them; +10% on inference alone breaks 373, on active training alone 360. When few plans are feasible, regret comparisons cover different plans (max regret falls from 6.7% to 0.6%), so they should not be read as "the models got better".
4. **Failures are not an artifact of tight limits or a coarse grid.** P2 fails on all 10 days at every power limit (2.45–3.0 MW) and capacity (1.1–1.5× peak), and a finer split grid adds failures. Using the dry plant saves water, so the optimizer fills it to whatever capacity exists: where using a resource pays, headroom is chosen by the optimizer, not set by the design.
5. **Two kinds of failure, one inequality.** A plan breaks a limit exactly when the error in its predicted slack exceeds the planned headroom, $\varepsilon>H$ (Fig. R10). P2 breaks the dry plant with $H\approx$ 0.1% and $\varepsilon\approx$ 1%: tiny error, zero headroom. C1/C2 break chiller capacity with $H$ = 5–7% and $\varepsilon$ = 6–7.5%: they do not model capacity derating, so no headroom they plan covers it.
6. **A margin works when it exceeds the error, and only on a limit the model contains.** 2% removes all of P2's failures (median cost 0.06% on the NYC sweep). C2 needs 6%, C1 2% on the 10 two-plant days (base limits). A margin on P2's breaking limits alone does the same job as a margin on all of them. C1 and C2 have no chiller-capacity limit to tighten; their breaches are covered only indirectly, through the plant-heat limits (C1: 8%).
7. **Water-model accuracy matters once water is a constraint.** Under a hard daily budget, W1–W4, whose decisions cost ≤ 0.4% when water was only priced, break the budget in 51–100% of plans, by up to 53% (W1) and 16% (W4). Plans within budget still cost ≤ 0.27% more. The budget solutions are certified within 0.25% of optimal.
8. **Water budgets need margins of 12.5–20%, and they must be tested on days they were not chosen on.** Removing every violation takes 15% for W4 (its worst case, not its 6–7% bias), 12.5% for W3, 20% for W2; W1 needs more than 20%. Margins chosen on 9 days and tested on the 10th succeed in 33–34 of 37 held-out cases for W2–W4; W3 and W4 still break the budget in 2 (one day), at a median cost of 0.10–0.12%. Margins chosen on the five mild NYC days fail on 9–16 of 17 synthetic cases: **a margin transfers from harsh weather to mild, not the reverse.**
9. **The common mechanism:** in the objective only error *differences* between plans matter (W1–W4: error level −2.8 to +1.0% of cost, spread across plans ≤ 0.33% median, regret ≤ 0.21%); at a binding constraint the error *level* matters relative to the headroom. Where using the resource pays, the optimizer drives that headroom to zero. The fidelity a model needs depends on whether its output enters the objective or a constraint.
10. **Off-site withdrawal has no fixed sign.** Moving heat from the tower to the dry plant lowers total water consumption for every responding generator tested. Total withdrawal falls unless the responding gas unit is once-through, in which case it rises by an order of magnitude more than the on-site saving.

**What is general and what is specific.**

| Claim | Strength |
|---|---|
| Objective errors cost only through their differences between plans; constraint errors act through their level vs headroom | mechanism (exact inequality, section 10) |
| An optimizer removes headroom where using the resource pays | mechanism (finite complementary slackness) |
| A margin must exceed the worst error at the binding limit, and can only act on a limit the model represents | mechanism |
| Free cooling can cost net electricity and water near its limit (fan and pump vs compressor) | mechanism; the band (11.1–12.05 °C) is numerical |
| Water ratio = rejected-heat ratio × water-per-heat ratio | identity; 0.955 × 1.095 is numerical |
| P2 fails at ≈ 1% error, C2 needs 6%, W4 15% | numerical, this site and these days |
| GPU power dominates feasibility | numerical, within ±5–10% of the tested job mix |
| Margins transfer from harsh to mild weather | empirical, 10 days from two datasets |

---

## 1. What changed in the reference

| Change | Before | Now | Why |
|---|---|---|---|
| Chiller efficiency (C3) | rated COP × Carnot ratio; COP 13.4 at the 18 °C condenser floor | equipment curves (EnergyPlus `Chiller:Electric:EIR`: manufacturer data for the wet plant, ASHRAE 90.1 baseline curve for the dry plant), same rated COP 6.1; COP 9.5 at 18 °C, full load | the Carnot ratio overstated low-lift COP; 160 real chillers have median 9.0 there |
| Part load | one generic EIR(PLR), 0.25 minimum | the machine's own EIRFPLR, 0.10 minimum (wet), 0.25 (air) | matched curves are meant to be used together |
| Below the minimum part-load ratio | power held at the minimum point (false loading) | the chiller cycles: $P=P(\mathrm{PLR_{min}})\cdot\mathrm{PLR}/\mathrm{PLR_{min}}$ | EnergyPlus semantics: in the source files the minimum part-load ratio equals the minimum unloading ratio |
| Staging | add a chiller only when the others are full | the number of chillers with the least power | the old rule made power *fall* when a chiller staged on (8–10% steps) |
| Chiller capacity | fixed | derates with condenser-side temperature (CAPFT), nameplate at 29.4 °C water / 35 °C air | feasibility results sit on capacity limits |
| Condenser-water limit | 32 °C, but the 4 K default was exempt | hard limit for every option while a chiller runs | equipment limit |
| Frontier | no feasibility record; silent fallback when no split was feasible | flags hours with no feasible split and reference violations; plotted as a water-value response curve (not a Pareto frontier), infeasible points marked | correctness |
| Convergence check | chosen operating points only | every option evaluated (all hours, splits, modes, approaches), on the quantities the physics uses | the optimizer compares all options |
| Sensitivities added | – | plate-HX pump head, planning margins (uniform and targeted), total capacity, split resolution, combined reference uncertainty, GPU power by component, chilled-water extrapolation, water-budget margins tested on held-out days | stress tests below |

C1 and C2 are unchanged: they use only the rating (constant COP; Carnot-scaled COP). They do not know the chillers' capacity derating or the condenser limit, which is part of their simplification. Equations: *Chiller to Flow to Heat to Power.md* §6; *Summary* appendix A.1.

**Verification.**
- `test_tower_modes.py`: all checks pass. They cover the rated COP (reproduced exactly), least-power staging (never above the old rule), and compressor power (continuous and nondecreasing in load from zero; slope ≤ 0.24 kW/kW; exactly half the minimum-point power at half the minimum part-load ratio). They also check that capacity derates above design, the 32 °C limit binds, and the HX head raises pump power only in free-cooling hours.
- Balance checks pass on every day. The largest last-pass change over all options is ≤ 0.002 K.
- **Cycling vs false loading** changes the reference cost by ≤ 0.05% on any day. It moves the low-temperature water edge of free cooling (3.75 → 4.0 °C) and nothing else in R2.
- **Tower lookup table (R9).** The optimizer reads tower performance from a precomputed Braun table; the same inputs were solved directly. Over the reference's operating hours (116 points), leaving water differs by ≤ 0.21 K, evaporation by ≤ 0.9%, chiller power by ≤ 0.004%. Over 1,500 random points the 95th percentiles are 0.28 K and 5.0%. The largest errors (up to 1.2 K, 23% evaporation) are all below 12% tower load at minimum fan in dry air, where the table's grid is coarse and the reference never operates. Above 15% load: 95th percentile 0.14 K and 1.0%.

### 1.1 Legacy ablation: what the old C3 got wrong (C3-legacy vs C3-corrected)

Instead of a fourth cooling model, the old reference is kept as a switchable configuration and used as a **planning model**: each version of C3 plans with P3 and W0, and its plan is scored by the corrected reference (10 two-plant days). The legacy configuration restores the Carnot COP, sequential staging and false loading. It keeps the corrected capacity derating and the 32 °C limit, so it is an ablation of the efficiency model, not an exact reproduction of the earlier runs.

| Planning model (P3-W0) | Energy prediction error | Days breaking a limit | Regret, median / max | HX hours, plan / reference |
|---|---:|---:|---:|---:|
| C3-legacy: Carnot COP, sequential staging | −4.3 to 0.0% | 4 | 0.00 / 0.18% | 72 / 73 |
| legacy + least-power staging | −4.4 to 0.0% | 4 | 0.00 / 0.12% | 68 / 73 |
| legacy + manufacturer curves (sequential staging) | 0.0 to +0.3% | 0 | 0.00 / 0.09% | 78 / 73 |
| C3-corrected (reference) | 0 | 0 | 0 | 73 / 73 |

- **The efficiency curve was the safety-relevant error.** With the Carnot COP the plan under-predicts facility energy by up to 4.3% and breaks the 2,550 kW limit on 4 synthetic days, by up to 2.2% (57 kW). With the manufacturer curves and the *old* staging rule it breaks nothing.
- **Staging and cycling change cost, not safety.** Their regret is ≤ 0.18% in every configuration. They matter for physical plausibility (Fig. R1b), not for which plans are chosen.

## 2. R1 · The corrected chiller

<img src="../Robustness_figs/R1_chiller_curves.png" width="100%">

*Fig. R1. (a) Full-load COP vs water entering the condenser, 12 °C chilled water, all curves normalized to COP 6.1 at the AHRI rating. (b) Plant COP vs load at 25 °C: sequential staging (dotted, and the previous model in orange) has saw-teeth; least-power staging is smooth. (c) Available capacity / nameplate.*

| Full-load COP at 12 °C chilled water | 18 °C | 25 °C | 31 °C |
|---|---:|---:|---:|
| previous C3 (Carnot-scaled) | 13.4 | 9.1 | 7.2 |
| corrected C3: Trane CVHE variable-speed | 9.5 | 7.7 | 6.6 |
| corrected C3, curves held at 8.9 °C (no extrapolation) | 8.8 | 7.2 | 6.2 |
| variant: York YT constant-speed | 9.4 | 7.6 | 6.4 |
| 160 EnergyPlus chillers, median (25–75%) | 9.0 (8.4–9.9) | 7.7 (7.1–8.3) | 7.2 (6.6–8.0) |

- **At low lift the previous chiller was about 40% too efficient at full load** (13.4 vs 9.0–9.5). At part load the variable-speed machine reaches COP ≈ 12 at 18 °C, so the earlier "COP ≈ 13 is too high" holds at full load but much less at part load.
- **Staging was the larger modeling error for plausibility.** With sequential staging, plant COP falls by up to 20% as the running chillers load up, then jumps back when the next one starts (Fig. R1b). Least-power staging removes the saw-teeth: at 60% load and 25 °C, plant COP is 9.45 (vs 8.73 sequential, same curve).
- **Capacity changes with weather.** The air-cooled plant has 11% more chiller capacity than nameplate at 25 °C dry-bulb and 7.5% less at 41 °C (the hot-dry day's peak). The wet chillers lose 4% at 31 °C condenser water.
- **Validity range.** The curves were fitted for 4.4–8.9 °C (wet) and 5–10 °C (air) chilled water; the plant runs at 12 °C, so every hour extrapolates. Holding the curves at the top of their range (a lower bound on the benefit of warm chilled water) lowers full-load COP by 6–8%. It moves no free-cooling breakpoint (section 3), and as a reference it adds 23 failed plans of 390 without changing the ranking (section 4).

## 3. R2 · Does free cooling still raise electricity in some weather?

<img src="../Robustness_figs/R2_free_cooling.png" width="100%">

*Fig. R2. Free cooling on vs off, C3 + W0, 60% load, dry-bulb = wet-bulb + 5 K. (a) Net electricity saved (compressor saved − extra fan − extra pump). (b) Tower water.*

| Case | HX saves both below | HX costs net electricity from | Net saved at 5 / 8 / 10 °C (W/kW) | Water at 8 °C | Break-even water price at 8 / 10 °C ($/m³) |
|---|---:|---:|---:|---:|---:|
| previous reference | 3.05 °C | 10.45 °C | 46.6 / 24.7 / 4.5 | +5.4% | 38 / 6 |
| **corrected reference** | **4.0 °C** | **11.10 °C** | **62.5 / 31.9 / 11.3** | **+4.6%** | **57 / 17** |
| corrected, false loading (no cycling) | 3.75 °C | 11.10 °C | 62.5 / 31.9 / 11.3 | +4.6% | 57 / 17 |
| corrected, no chilled-water extrapolation | 4.25 °C | 11.10 °C | 68.2 / 35.0 / 12.4 | +4.3% | 67 / 20 |
| constant-speed chiller | 4.45 °C | 11.05 °C | 74.1 / 39.4 / 13.0 | +3.8% | 85 / 21 |
| corrected + HX head 35 kPa | 3.9 °C | 10.80 °C | 59.7 / 29.0 / 8.4 | +4.9% | 50 / 12 |
| corrected + HX head 70 kPa | 3.75 °C | 10.55 °C | 57.0 / 26.1 / 5.4 | +5.1% | 43 / 8 |

The HX is useful up to 12.0–12.1 °C in every case.

- **Both reversals survive the correction, the electricity one in a narrower band.** Free cooling raises total cooling electricity only between 11.1 and 12.05 °C (0.95 K, was 1.65 K). Real chillers make the compressor saving larger, so the electricity reversal shrinks, but the fan penalty does not depend on the chiller, so it does not disappear.
- **Why free cooling can use more water.** Tower water is rejected heat times water per unit of heat, so the on/off ratio splits exactly:
$$\frac{W_{on}}{W_{off}}=\frac{Q^{rej}_{on}}{Q^{rej}_{off}}\cdot\frac{\lambda_{on}}{\lambda_{off}}$$
At 8 °C: $0.955\times1.095=1.046$. Free cooling removes compressor heat (−4.5% rejected heat), but the tower then works at a colder water temperature, where more of the heat leaves by evaporation (+9.5% water per unit of heat). The second effect wins above 4.0 °C, in every case tested (same split, ±0.01).
- **HX pumping matters at the margin.** 70 kPa of plate-HX head moves the reversal back to 10.55 °C and halves the net saving at 10 °C (11.3 → 5.4 W/kW). It is comparable to the effect of the chiller curve, so branch hydraulics would be the next physical detail worth adding *if* partial free cooling becomes a headline result.
- **Neither cycling nor extrapolation moves the electricity reversal** (11.1 °C in both). Cycling only matters near full free cooling, where the residual chiller load is tiny.

### 3.1 R2b · When is free cooling worth it? A regime map

The HX decision is an economic test: run it when $c_e S_E>c_W^{eff}\Delta W$, with $S_E$ the net electricity saved, $\Delta W$ the extra water, and $c_W^{eff}$ = 13.5 \$/m³ evaporated (4/3 × \$2 withdrawal + 1/3 × \$2.5 discharge + \$10 scarcity). The map covers load 10–100% × wet-bulb −2 to 16 °C, at two electricity prices.

<img src="../Robustness_figs/R2b_regimes.png" width="100%">

*Fig. R2b. HX decision regimes, corrected reference, dry-bulb = wet-bulb + 5 K.*

| Electricity price | Saves electricity and water | Saves electricity, costs water: worth it | not worth it | Costs electricity |
|---|---:|---:|---:|---:|
| \$0.06/kWh | 49% | 37% | 10% | 4% |
| \$0.12/kWh | 49% | 42% | 5% | 4% |

*(share of the load × weather points where the HX can run)*

- **Half the time free cooling is a free lunch; most of the rest it is a price decision.** The "not worth it" band sits at 9.5–12.5 °C and mid load; doubling the electricity price halves it.
- **The band that costs electricity (4%) is a thin strip just below the HX limit**, wider at mid load where the extra fan and pump work is largest relative to the compressor saving.

### 3.2 R2c · The fan decision: heat term vs intensity term

Lowering the tower approach (more fan) cools the condenser water, so the compressor and the rejected heat fall, but the tower evaporates more per unit of heat. With midpoint averages ($\bar\lambda$, $\bar Q$) the change splits exactly:
$$\Delta W=\bar\lambda\,\Delta Q^{rej}+\bar Q\,\Delta\lambda$$

| Wet-bulb | Approach 4 K → | ΔW (L/h) | heat term | intensity term | Δ fan (kW) | Δ compressor (kW) |
|---:|---|---:|---:|---:|---:|---:|
| 18 °C | 2 K | +75 | −5 | +80 | +14.6 | −3.9 |
| 18 °C | 8 K | −133 | +24 | −157 | −13.8 | +19.2 |
| 24 °C | 2 K | +169 | −14 | +183 | +24.4 | −10.4 |
| 24 °C | 8 K | −88 | +32 | −120 | −5.2 | +25.1 |

*(chiller mode, 60% load; full table for 10–24 °C in robustness_tables.md)*

- **The intensity term dominates.** More fan saves compressor heat, but the colder tower water raises water per unit of heat 4–16 times more than the heat term saves. So lowering the approach always costs water here, and raising it saves water at the price of compressor power.
- **At wet-bulb ≤ 10 °C the approach does not matter**: the condenser water is held at its 18 °C floor whichever approach is chosen.

## 4. R6 · Do the conclusions depend on the chosen reference?

The same 39 plans (two-plant, 10 days, made once with the base assumptions) are scored against eleven reference configurations, each changing one thing. The reference re-solves its own optimum under each configuration. Rank agreement is measured two ways, because different references exclude different plans: over **all plans** (cost ranking, feasibility ignored) and over **plans feasible under both** references (the same plans on both sides). Both use per-day relative regret, so plans are compared within the same decision problem.

<img src="../Robustness_figs/R6_reference_variants.png" width="100%">

*Fig. R6. (a) Failed plans (no plan, or a limit broken under that reference). (b) Largest regret among feasible plans.*

| Reference | Failed plans (of 390) | Worst violation, median / max | Spearman vs base: all plans / feasible under both | Max regret, feasible plans (%) |
|---|---:|---:|---:|---:|
| base (corrected) | 170 | 0.9% / 9.0% | 1 / 1 | 6.65 |
| chiller: Carnot COP (previous) | 132 | 0.9% / 9.0% | 0.99 / 0.99 | 6.56 |
| chiller: constant speed | 240 | 1.0% / 17.8% | 1.00 / 1.00 | 6.79 |
| chiller: no chilled-water extrapolation | 193 | 0.9% / 9.2% | 1.00 / 1.00 | 6.69 |
| HX head +50 kPa | 175 | 0.9% / 9.0% | 1.00 / 1.00 | 6.87 |
| water: W4 (measured tower) | 170 | 0.9% / 9.0% | 0.98 / 0.99 | 6.60 |
| GPU power +10% | 390 | 6.6% / 16.2% | 0.96 / – (none feasible) | – |
| GPU power −10% | 1 | 1.8% | 0.99 / 1.00 | 6.85 |
| GPU inference +10% | 373 | 3.2% / 11.9% | 0.96 / 1.00 | 2.55 |
| GPU training (active) +10% | 360 | 3.9% / 13.3% | 0.99 / 1.00 | 3.45 |
| GPU idle +10% | 234 | 0.8% / 9.0% | 1.00 / 1.00 | 6.67 |
| GPU host overhead +10% (node/GPU 1.50 → 1.55) | 313 | 2.3% / 11.4% | 0.97 / 1.00 | 4.72 |

- **Among feasible plans and the references tested, which models are worse does not depend on the reference** (Spearman 0.96–1.00 over all plans, 0.99–1.00 over plans feasible under both). Wherever they have feasible plans, C1 stays the costliest (max regret 5.5–5.8%), then C2 (3.0–3.2%), P1 (0.1–1.5%), the water models (≤ 0.4%). Under GPU +10% no original plan is feasible, so there is no feasible ranking to compare, only the cost ranking.
- **Feasibility depends on the reference, and mostly on IT power.** If GPU power is really 10% higher than assumed (the size of the unseen-job error, 11.5%), every one of the 390 plans breaks the 2,550 kW limit, by 0.7–16% (median 6.6%), though the reference itself can re-plan feasibly. If it is 10% lower, only one plan fails, and **P2's ten failures disappear**: P2's failures are a headroom effect, not a property of P2.
- **Which GPU power matters: whatever runs in the peak hours.** +10% on inference alone breaks 373 plans, on active training alone 360. Idle power matters least (234 vs 170 at base), because training is on in the binding hours. The host overhead (CPUs, memory, fans) scales every GPU node, so +10% of it (+3.3% of node power) already breaks 313.
- **Most failures are small.** The median worst violation is ≈ 0.9% of a limit (about 13 kW), except under higher GPU power. The constant-speed chiller (less efficient at part load, different capacity curve) adds failures for almost every model, including the base reference's own plan on 5 of 10 days, by 0.3–0.8% of the power limit. So does dropping the chilled-water extrapolation (the reference's own plan fails on 5 days).
- **The water reference barely matters**, as before: W4 instead of W0 as the reference changes no failure and ≤ 0.15 points of regret.
- **Requested = realized decisions.** The plan's requested HX mode and approach are realized in every hour of every plan and reference; the complete-decision regret (decisions kept) is therefore the regret of the plan as requested.

### 4.1 R6b · Several reference assumptions wrong at once

Real uncertainty is not one assumption at a time. The same 39 plans × 10 days are scored against every combination of four uncertain reference assumptions: chiller curve {variable-speed, constant-speed} × plate-HX head {0, 50 kPa} × water reference {W0, W4} × GPU power {−5%, 0, +5%} = 24 configurations (`robustness_experiments.py refcomb`).

<img src="../Robustness_figs/R6b_combined_reference.png" width="100%">

*Fig. R6b. (a) Failed plans (of 10 days) for one simplified layer at a time, under each configuration (VS/CS = variable/constant-speed chiller). Columns are grouped by GPU power: −5%, 0, +5%. (b) Rank agreement with the base reference.*

| Factor | Levels | Failed plans of 390 (mean over the other factors) |
|---|---|---:|
| GPU power | −5% / 0 / +5% | 37 / 206 / 353 |
| chiller curve | variable / constant speed | 173 / 225 |
| plate-HX head | 0 / 50 kPa | 198 / 199 |
| water reference | W0 / W4 | 199 / 199 |

- **Within these ranges, IT power dominates feasibility; the chiller curve is second; HX head and water reference barely matter.** ±5% of GPU power moves the failed plans from 37 to 353 of 390, more than any cooling assumption.
- **Errors compound.** GPU −5% alone looks safe (1 failure with variable-speed chillers), but with constant-speed chillers 73 plans fail, all of them C1 or C2 combinations (mild, shoulder and NYC days). Testing one assumption at a time would have missed this.
- **The ranking holds among the plans that can be compared.** Spearman vs base is 0.96–1.00 over all plans and 0.91–1.00 over plans feasible under both. The lowest values (0.91) are under constant-speed + W4 + GPU +5%, where only 29 plans remain feasible.
- **Under GPU +5% only conservative plans survive.** The 29–46 feasible plans come from P1 (which over-predicts power) and a few C1 plans; max regret among them falls from 6.7% to 0.6–3.4%. That is selection, not better models: regret comparisons over different feasible sets are not comparable, and over-prediction acts as insurance when the binding quantity is uncertain.

## 5. R5 · Are failures specific to the tight limits?

The 2,550 kW limit was chosen as about the least that kept all models feasible, so the earlier failures could be an artifact of a tight design. Here the facility power limit (2.45–3.0 MW) and the total cooling capacity (1.1–1.5 × peak heat, half wet, half dry) are swept; 10 days each, two-plant.

<img src="../Robustness_figs/R5_phase.png" width="100%">

*Fig. R5. Failed plans (of 10 days) for one simplified layer at a time; second line: worst violation, % of the broken limit. P3-W0-C3 (not shown) and W3 never fail; the reference has a plan in every cell.*

- **Generous limits do not remove P2's failures: it fails on all 10 days in every cell**, by 0.3–1.0% of a limit. Its broken limit is almost always the dry plant's capacity, with all the heat sent to the dry plant (s = 0): the dry plant uses no water, so the optimizer fills it to whatever capacity is installed. **Headroom is chosen by the optimizer, not set by the design**: a capacity that is cheap to use binds however large it is, and a model that under-predicts the load on it breaks it.
- **C2's failures do depend on the limit** (4–9 of 10 days at 2.45–2.55 MW, 1–2 at 2.65 MW and above). They are on the facility power limit (section 6), which stops binding when it is loose.
- **The hot-dry day fails for C2 in all 24 cells and for C1 in 20** (4–6 afternoon hours): the air-cooled chillers lose up to 7.5% of their capacity at 41 °C ($1/0.925-1=8.1\%$ overload), which C1 and C2 do not represent. Its size depends on the power limit: 6.8–8.0% once the limit is loose (≥ 2.8 MW), but 0–2% at 1.2–1.35× capacity and ≤ 2.55 MW, where the power limit already holds dry-plant use down. (At 1.1× capacity the hot-humid day fails too, by 1.8%.) Larger sizing does not remove a missing physical limit; a margin covers it only if sized to its worst case (section 9).
- **P1 and W3 never fail**, because P1 over-predicts the binding loads and W3's water does not enter any limit.

## 6. R4 · Can a planning margin make simple models reliable?

Each model plans with every limit (facility power, plant and tower capacities, C3's chiller capacity) scaled by $(1-m)$, and the plan is scored with the reference at the true limits. NYC sweep: 5 price adders × 3 tower shares × 5 days = 75 scenario-days.

<img src="../Robustness_figs/R4_margin.png" width="100%">

*Fig. R4. (a) Failed plans (no plan found, or a limit broken under the reference). (b) Worst violation. (c) Median regret of feasible plans, vs the reference's own plan without a margin. P1 and W3 overlap at zero in (a) and (b).*

| Model (others at reference level) | Bias at the binding limit | Margin 0 | 0.5% | 1% | 2% | 3% | Regret at 2%, median / max |
|---|---|---:|---:|---:|---:|---:|---:|
| P2 (quadratic IT power) | under-predicts ≈ 1% | 51 broken | 34 | 25 | **0** | 0 | 0.06 / 0.73% |
| C2 (weather COP) | under-predicts up to 6% (dry plant) | 15 broken | 15 | 19 | 24 | 15 | 0.17 / 2.2% |
| C1 (constant COP) | over-predicts 10–15% | 5 no plan | 20 | 20 | 20 | 25 | 1.32 / 8.9% |
| P1 (linear IT power) | over-predicts | 0 | 0 | 0 | 0 | 0 | 0.25 / 1.6% |
| W3 (USGS water fit) | water only in the cost | 0 | 0 | 0 | 0 | 0 | 0.01 / 1.0% |

- **A small margin makes P2 reliable, cheaply.** 2% removes all 51 failures, at a median regret of 0.06% (max 0.73%): its error is small (≈ 1%) and one-signed. The margin works exactly when it exceeds the error at the binding limit.
- **C2's error is larger than any margin tested.** All its violations are on the facility power limit: its Carnot-scaled COP for the air-cooled chillers is far too optimistic in mild weather (8.3 vs 5.2 at 10 °C dry-bulb, Fig. R1), so in the 32 violated hours it under-predicts facility power by 53–149 kW (up to 6% of the limit), more than the 25–136 kW of headroom it planned. A 3% margin cuts the worst violation from 3.5% to 0.6% but does not remove it on this sweep; on the 10 two-plant days, 6% does (section 9). A margin fixes a known bias cheaply; it can also cover a missing physical effect, but only if sized to that effect's worst case, which a simple model cannot tell you.
- **Over-prediction gives the opposite failure.** C1 never breaks a limit, but a margin makes it find no plan more often (5 → 25 of 75): false infeasibility.
- **The price of a margin, for a model that does not need one**, is the increase in optimal cost when the limits are tightened (a finite difference, since the problem is discrete): 2% costs W3 and P1 up to 1.0–1.6% (median ≈ 0), 3% up to 1.2–1.9%.

## 7. R7 · Is the 10% wet/dry split grid too coarse?

P2's violations are ≈ 1% of the dry plant's capacity, while the wet/dry split moves in 10-point steps, so the failures could be a grid artifact. The NYC sweep was re-solved with steps of 10, 5 and 2% (reference re-solved on each grid).

| Split step | P2: plans breaking a limit (of 75) | P2: worst violation | P1: regret median / max | Reference cost vs the 10% grid |
|---|---:|---:|---:|---:|
| 10% | 51 | 0.97% | 0.24 / 1.28% | – |
| 5% | 51 | 0.97% | 0.24 / 1.16% | −0.25% |
| 2% | **55** | **1.34%** | 0.29 / 1.02% | −0.33% |

- **A finer grid does not remove P2's failures; it adds some.** With finer control the optimizer gets even closer to the dry plant's capacity, so the same ≈ 1% under-prediction breaks it at least as often. This is the mechanism of section 10, not a discretization artifact.
- **The 10% grid costs the reference only 0.25–0.33%**, and regrets move by ≤ 0.26 points. The conclusions do not depend on the split resolution.

## 8. R3 · Hard water budget: when does water-model accuracy matter?

So far water entered only the cost, and the water model barely mattered (regret ≤ 0.4%). Here it becomes a hard daily limit. Two-plant, 10 days, P3-Wj-C3 (j = 0…4), budget $B$ = 90/80/70/60% of the reference's water when water has no scarcity value (tariffs only):
$$\min_{d}\ \sum_t c_{e,t}P^{fac}_t(d)+c_{wd}W^{wd}_t(d)+c_{dis}W^{dis}_t(d)\qquad\text{s.t.}\qquad \sum_t \widehat W^{cons}_t(d)\le B$$
with $\widehat W$ the model's own prediction. **Method:** Lagrangian relaxation, $L(\mu)=\min_d\big[J(d)+\mu(\widehat W(d)-B)\big]$, solved by the existing DP with $\mu$ as the water price (41-point grid, then 8 bisection steps). The plan reported is the cheapest one found that meets the budget; $\max_\mu L(\mu)$ is a lower bound on the true constrained optimum, so the **dual gap** (cost − bound)/cost certifies how far from optimal it can be. A price sweep alone would not, because the problem is discrete; with the bound it is checked: **the largest gap is 0.25%** (median < 0.01%). Plans are complete decisions (jobs, split, HX mode, approach) scored with W0. On the cold day the reference cannot go below 90% (the dry plant is already full), so budgets ≤ 80% cover 9 days.

<img src="../Robustness_figs/R3_water_budget.png" width="100%">

*Fig. R3. (a) Water the plan actually uses (W0) vs the budget it was planned for (median, min–max over days). (b) Share of plans that break the budget. (c) Regret of the plans that stay within it; W4 has none.*

| Water model in the optimizer | Predicted / actual water (median) | Plans that break the budget | Worst overshoot | Regret within budget (max) |
|---|---:|---:|---:|---:|
| W0 (= reference) | 100% | 0 of 37 | never over | 0 |
| W1 heat only | 96–97% | 20 of 36 (synthetic 100%, NYC 20%); 1 day no plan | +53% (hot-dry) | 0.11% |
| W2 + additive weather | 97–99% | 26 of 37 | +20% | 0.21% |
| W3 heat × weather | 99.2–99.6% | 19 of 37 | +12% | 0.27% |
| W4 measured tower + fan | 93–94% | 36 of 36; 1 day no plan | +16% | – |

- **With water as a constraint, every simplified water model breaks the budget on many days, the same models whose decisions were nearly free when water was only a price.** The mechanism is the one of section 10: the optimizer spends the budget to the last liter, so the model's level error on that day becomes the overshoot.
- **Bias predicts the failure rate, spread predicts the size.** W4 is 6–7% low on every day (fitted on a smaller pilot tower, after the 1.119 normalization), so it breaks the budget every time, by 2–16% (median 6%). W3 is nearly unbiased on average but its error changes sign between days, so it breaks about half the time, by up to 12%. W1 ignores weather: in hot-dry air it predicts 37 m³ for a plan that uses 57 m³.
- **Cost accuracy is not the issue.** Plans that stay within budget cost at most 0.27% more than the reference's. As with P2 and power, the fix is a margin sized to the worst error at the binding constraint, or a better level estimate, not a better marginal (per-kWh) estimate. W4's typical bias (6–7%) is not enough: its worst overshoot (16%) needs $0.157/1.157=13.6\%$. Section 9 measures the margins directly.

## 9. R8 · Safety margins, chosen on some days and tested on others

Sections 6 and 8 show that a margin fixes a constraint failure when it exceeds the error at the binding limit. Two questions remain: how large must it be, and does a margin that removes every violation on the days used to choose it also work on a new day? Each model plans to $(1-m)\times$ every limit (power and capacities, R8b) or $(1-m)\times$ the daily water budget (R8a), and the plan is scored against the true limit with the reference. Two-plant, 10 days (5 synthetic, 5 NYC); water: 4 budget levels per day (90–60%, 37 cases); power: base limits (2,550 kW, 1.2× capacity).

**Three outcomes.** Every case ends in exactly one: **success** (a plan is found and meets every reference limit), **unsafe** (a plan is found and breaks a limit), or **no plan** (the margin makes the model's problem infeasible). Success is the principal metric. The **margin increment** is the regret at $m$ minus the same model's regret at $m=0$ on the same case: the cost of the margin itself, separate from the model's own error.

**Calibration rule.** The margin is the smallest grid value with no violation on the calibration days. Three tests:
- **in-sample:** chosen on all 10 days, scored on the same days (zero violations by construction; what "eliminating all observed violations" means);
- **leave-one-day-out:** chosen on 9 days, scored on the 10th, repeated for each day;
- **cross-dataset:** chosen on the synthetic days, scored on NYC, and the reverse.

<img src="../Robustness_figs/R8_margins.png" width="100%">

*Fig. R8. Top: water budget (W1–W4). Bottom: power and capacity limits. (a, e) Success; (b, f) unsafe plan; (c, g) no plan found (false infeasibility); (d, h) margin increment, median over successful cases.*

| Model | Unsafe at m = 0 | Margin, in-sample | Leave-one-day-out: margins / held-out success / unsafe | Held-out regret, median / max | Synthetic → NYC: unsafe | NYC → synthetic: unsafe |
|---|---:|---:|---:|---:|---:|---:|
| **Water budget** (of 37) | | | | | | |
| W1 heat only | 20 | > 20% | none ≤ 20% works | – | – | 5%: 16 of 17 |
| W2 + additive weather | 26 | 20% (3 no plan) | 20% / 34 / 0 | 0.26 / 1.59% | 20%: 0 of 20 | 5%: 10 of 17 |
| W3 heat × weather | 19 | 12.5% | 10–12.5% / 33 / **2** | 0.10 / 0.61% | 12.5%: 0 of 20 | 2.5%: 12 of 17 |
| W4 measured tower + fan | 36 | 15% | 12.5–15% / 34 / **2** | 0.12 / 0.33% | 15%: 0 of 20 | 7.5%: 9 of 17 |
| **Power and capacity** (of 10) | | | | | | |
| P2 quadratic IT power | 10 | 2% | 2% / 10 / 0 | 0.17 / 0.47% | 2%: 0 of 5 | 2%: 0 of 5 |
| C1 constant COP | 2 | 2% | 1–2% / 9 / **1** | 2.08 / 5.55% | 2%: 0 of 5 | 0%: 2 of 5 |
| C2 weather COP | 4 | 6% | 4.5–6% / 9 / **1** | 0.35 / 3.07% | 6%: 0 of 5 | 0%: 4 of 5 |
| P1, W3 | 0 | 0% | 0% / 10 / 0 | ≤ 0.31 / 0.80% | 0% | 0% |

- **Water budgets need large margins, set by the worst case, not the bias.** W4 is 6–7% low on average, but removing every violation takes 15% (12.5% leaves two, by up to 0.7%), as $m\ge e/(1+e)$ predicts for its 16% worst overshoot. W3 needs 12.5%, W2 20% (with 3 days of false infeasibility), and W1 more than 20%: in hot-dry air it predicts 37 m³ for 57 m³, which needs $m\ge35\%$. The margin increment is small: 0.1–0.3 points median.
- **In-sample "zero violations" overstates reliability.** Chosen on 9 days, the margins succeed in 33–34 of 37 held-out water cases and 9–10 of 10 power days; W3 and W4 are still unsafe in 2 water cases (both on one day), C1 and C2 on 1 power day. This is consistent with the conditional $n/(n+1)$ heuristic of section 10, which is not a guarantee here. A deployed margin needs an explicit allowance for days unlike the calibration set.
- **A margin transfers from harsh weather to mild, not the reverse.** Chosen on the synthetic days (which include hot-dry and hot-humid days), every margin also works on NYC. Chosen on the five mild NYC days, they fail on 9–16 of 17 synthetic water cases, and C1/C2 get no margin at all (they never fail in NYC) and then fail on 2–4 of 5 synthetic days. The calibration days must include the binding conditions.
- **Margins have two costs and are not always monotone.** Beyond the error, a margin buys false infeasibility: C1 finds no plan on 4 of 10 days at 6% and on all 10 at 8%; P1 on 5 at 8%. And a margin changes the plan, not only its slack: at 2%, C2's new plans break the power limit on three NYC days that passed at 0% (by 0.1–0.2%), so its unsafe days go 4 → 6 before falling to 0 at 6%.
- **The power and water results are the same mechanism.** P2's ≈ 1% under-prediction needs 2% (on this grid); C2's power under-prediction of up to 6% of the limit needs 6%; W4's 16% overshoot needs 13.6–15%. Where the error is small and stable (P2), a margin is a cheap fix; where it is large or changes with the weather (W1, C1/C2's derating), the margin must be sized on the worst conditions, which only a better model or measured data reveals.

### 9.1 R8c · Targeted margins: tighten only the limits that break

A uniform margin tightens every limit, including those a model predicts well. A targeted margin tightens only the limits the model's base plans break (from R10): P2 → facility power, dry plant heat, chiller capacity; C2 → facility power (+ plant heat, see below); C1 → plant heat. Single-limit margins are shown for contrast.

| Model | Margin on | Smallest margin with 10/10 success | Success at 2 / 4.5 / 8% | No plan at 8 / 10% | Median regret there |
|---|---|---:|---:|---:|---:|
| P2 | all limits | 2% | 10 / 10 / 10 | 0 / 2 | 0.17% |
| P2 | power + dry heat + chiller capacity | 2% | 10 / 10 / 10 | 0 / 2 | 0.17% |
| P2 | dry heat only | none ≤ 10% | 6 / 5 / 5 | 0 / 0 | – |
| P2 | power only | none ≤ 10% | 0 / 0 / 0 | 0 / 2 | – |
| C2 | all limits | 6% | 4 / 9 / 10 | 0 / 2 | 0.59% |
| C2 | power + plant heat | 6% | 4 / 9 / 10 | 0 / 2 | 0.59% |
| C2 | power only | none ≤ 10% | 6 / 8 / 9 | 0 / 1 | – |
| C1 | all limits | 2% (9/10 at 4.5%) | 10 / 9 / 0 | 10 / 10 | 1.86% |
| C1 | plant heat (wet + dry) | 8% | 9 / 9 / 10 | 0 / 0 | 1.25% |
| C1 | power only | none ≤ 10% | 9 / 8 / 0 | 10 / 10 | – |

- **Each breaking limit needs its own margin.** P2 breaks the dry plant in 45 hours and the power limit in 8 (R10). A margin on either alone leaves the other unprotected, and tightening one pushes the plan onto the next. A margin on its breaking set works at 2%, exactly like the uniform one, so the extra limits cost nothing.
- **A margin can only protect a limit the model contains.** C1 and C2 break *chiller capacity* (R10), which they do not model, so a chiller-capacity margin does nothing for them (checked: the plans do not change). They can be protected only indirectly, by tightening the plant-heat limits until the chillers are never loaded to their derated capacity. For C1 this takes 8%, and then it never loses its plan and costs less than the uniform margin (1.25% vs 1.86% median regret). The uniform 2% succeeds only by accident of the plan change (9/10 at 4.5%, 0/10 at 8%).
- **Use:** size a margin per limit, from the error at that limit, and add the missing physics (here: chiller derating) rather than a proxy margin when it can be modeled.

## 10. The common mechanism: objective vs constraint

Let a model predict $\hat C(d)$ and $\hat g(d)$ for a plan $d$, with errors $\delta(d)=\hat C(d)-C(d)$ in the objective and $\varepsilon(d)=g(d)-\hat g(d)$ in a constrained quantity (power, cooling load, water) with limit $G$.

- **In the objective, only differences of the error between plans matter.** With exact optima over the same feasible set,
$$C(\hat d^*)-C(d^*)\;\le\;\max_d\delta(d)-\min_d\delta(d).$$
A constant bias ($\delta(d)=\delta_0$) costs nothing. Measured over the 39 candidate plans of each day (fixed decisions, P3/C3 power), W1–W4 have error levels of −2.8 to +1.0% of the optimal cost but spreads of only 0.09–0.33% (median; max 0.5–1.3%), and their realized regret (≤ 0.21%) stays below the spread in every case:

| Water model | Error level, mean δ / cost, range over days | Spread max δ − min δ, median / max | Realized regret, max |
|---|---:|---:|---:|
| W1 heat only | −2.77 to +1.02% | 0.33 / 1.32% | 0.20% |
| W2 + additive weather | −0.67 to +0.16% | 0.30 / 1.23% | 0.21% |
| W3 heat × weather | −0.66 to +0.17% | 0.09 / 0.54% | 0.05% |
| W4 measured tower + fan | −0.72 to +0.19% | 0.18 / 0.52% | 0.13% |

  The intercepts do not cancel exactly (the spread is not zero); they cancel enough that the level error, 2–36% of water, becomes ≤ 0.21% of cost.
- **In a constraint, the level of the error at the binding point matters, with its sign.** The plan satisfies $\hat g(\hat d)\le G$; it is infeasible when
$$\varepsilon(\hat d)\;>\;G-\hat g(\hat d)\;=\;H(\hat d)\quad(\text{headroom}).$$
When the model also gets the limit wrong (C1/C2 do not know that chiller capacity falls in hot weather), the same holds with $\varepsilon=H-S$, the error in the predicted slack, where $S=G-g$ is the true slack: the plan is infeasible exactly when $S<0$, i.e. when $\varepsilon>H$.
- **The optimizer removes headroom only where using the resource pays.** In a continuous problem this is complementary slackness, $\lambda\,H(\hat d)=0$ with $\lambda\ge0$ the shadow price. The scheduling problem here is discrete, so the statement is used in finite form: if loosening the limit would lower the optimal cost, the optimum uses it up to the decision grid ($H\approx0$) and any under-prediction there breaks the limit. If it would not, the slack is whatever the plan leaves, and errors smaller than it do nothing. This is why the dry plant's capacity binds at every size tested (it saves water, section 5), while the facility power limit binds, and C2 fails on it, only when it is tight.
- **A margin $m$ trades the two.** Planning with $\hat g\le(1-m)G$ guarantees feasibility when $\varepsilon\le mG$. Its price is the finite increase in optimal cost when the limit is tightened by $mG$ (≈ $\lambda mG$ only where that cost is differentiable); section 9 measures it directly as the margin increment. For a relative error, true $=(1+e)\times$ predicted, it needs $m\ge e/(1+e)$: covering W4's worst overshoot of 16% takes 13.6%, not its typical bias of 6–7%. It acts only on a limit the model represents (section 9.1).
- **A margin chosen from data covers the errors seen, not future ones.** If each day had one required margin, days were exchangeable, and more margin never hurt, the largest required margin over $n$ calibration days would cover a new day with probability at least $n/(n+1)$ (90% for $n=9$). Neither of the last two conditions holds here: a margin changes the plan, so violations can rise with it, and large margins return no plan (section 9). So $n/(n+1)$ is a conditional heuristic, not a guarantee for the procedure used, and a new day unlike the calibration days has no bound at all. The evidence is empirical: section 9 chooses margins on some days and scores them on others.

### 10.1 R10 · Every failure on one diagram

<img src="../Robustness_figs/R10_error_vs_headroom.png" width="100%">

*Fig. R10. (a) Every hour of every base plan, for every hourly limit: error in the predicted slack ε vs planned headroom H (% of the limit). Points above the diagonal break the limit. (b) The daily water budget, all margins 0–20%: ε = (W − Ŵ)/B vs H = (B − Ŵ)/B.*

| Model | Broken limit | Hours | Planned headroom H, median | Error ε, median / max |
|---|---|---:|---:|---:|
| P2 | dry plant heat | 45 | 0.10% | 0.95 / 1.13% |
| P2 | facility power | 8 | 0.06% | 0.13 / 0.15% |
| C2 | facility power | 14 | 0.17% | 0.61 / 6.2% |
| C2 | dry chiller capacity | 3 | 5.0% | 6.2 / 7.2% |
| C1 | dry chiller capacity | 3 | 6.6% | 7.2 / 7.5% |
| C1 | wet chiller capacity | 3 | 0.13% | 1.5 / 2.1% |

- **Two failure types.** Headroom failures sit at $H\approx0$ with small $\varepsilon$ (P2: 1%): the optimizer spent the headroom and a small error broke it. Missing-physics failures sit at large $H$ and larger $\varepsilon$ (C1/C2 on the dry chillers: 5–7% planned, 6–7.5% error): the model thought it had room, but the limit it planned against does not exist in hot weather.
- **The water budget (b) is the same picture**: points spread over ε = −8 to +21% at every margin, and those above the diagonal break the budget. A larger margin moves the cloud right, but W1's spread reaches past 20%.

**P2's error by hardware.** In P2's own plans, P2 − P3 (kW, mean; negative = P2 under-predicts). The dry-plant error is the plant error times the dry share, $\Delta Q^{dry}=(1-s)\Delta Q^{plant}$ (checked: equal to rounding):

| Hours | n | ΔCPU | ΔGPU inference | ΔGPU training | ΔQ_plant | ΔQ_dry | Planned headroom |
|---|---:|---:|---:|---:|---:|---:|---:|
| breaking the dry plant | 45 | +8.4 | +8.5 | −30.3 | −15.0 | −11.9 | 2.8 kW |
| other hours, training on | 155 | +13.8 | +8.8 | −30.3 | −8.5 | −6.6 | 84.5 kW |
| training off | 40 | +21.1 | +9.2 | 0 | +33.6 | +23.7 | 408 kW |

- **P2's failure is a training-GPU error.** P2's quadratic curve under-predicts active training by 30 kW and over-predicts CPUs and inference by 17 kW. The net under-prediction (−13.5 kW of IT power, −15 kW of heat) appears only while training runs, and the optimizer plans those hours with 2.8 kW of headroom on the dry plant. With training off, P2 over-predicts and never fails.

This is the predict-then-optimize distinction (Elmachtoub & Grigas, *Smart "Predict, then Optimize"*, Management Science 2022) and the optimizer's curse (Smith & Winkler, Management Science 2006) applied to physical layers. **The required fidelity of a model depends on how its output enters the problem: the objective needs differences right, a binding constraint needs levels right relative to the headroom.**

| | Objective (cost) | Binding constraint (limit, budget) |
|---|---|---|
| What must be accurate | cost *differences* between candidate plans | the predicted requirement near the limit (its level and sign), and the limit itself |
| Can a systematic bias be harmless? | yes, if it is the same for every plan | no, if it under-predicts |
| Consequence of error | regret (here ≤ 0.4% for W1–W4, ≤ 6.7% for C1) | infeasibility (P2, C2; W1–W4 under a budget: 51–100%) |
| Remedy | better *relative* predictions | calibration, a margin sized to the error at that limit, or the missing physics |

## 11. What changed in the earlier results

Every main run was repeated with the corrected reference (8 flag combinations, the 75-scenario NYC sweep, all figure scripts), and again after adding chiller cycling (regret moves by ≤ 0.3 points; no conclusion changes). Full before/after tables: [robustness_tables.md](../Robustness_figs/robustness_tables.md), section R0.

| Result | Previous reference | Corrected reference | Conclusion |
|---|---|---|---|
| PUE, tower-only (synthetic / NYC) | 1.017–1.140 / 1.078–1.105 | 1.017–1.139 / 1.091–1.119 | unchanged / slightly higher (lower COP at low lift) |
| PUE, two-plant (synthetic / NYC) | 1.17–1.38 / 1.25–1.30 | 1.17–1.40 / 1.28–1.34 | slightly higher (air-cooled curve) |
| C2 energy error, tower-only | −2.4 to +1.1% | −3.2 to +1.3% | C2 now mostly under-predicts (Carnot COP optimistic) |
| Max regret, 36 tower-only combinations (re-pick) | 0.44% | 0.53% | unchanged: tower-only model choice barely matters |
| Free cooling raises electricity | 10.4–12.1 °C | 11.1–12.05 °C | survives, narrower |
| Fan decision (approach chosen hourly), water synthetic / NYC | −5.3% / −1.2% | −6.2% / −1.7% | slightly larger |
| NYC sweep: P2 plans breaking limits | 45 of 75 (all P2 combos 35–59) | 51 of 75 (all P2 combos 35–73) | survives |
| NYC sweep: C2 plans breaking limits | 0 of 75 | **15 of 75** | new: C2's air-cooled COP is too high (section 6) |
| NYC sweep: C1 max regret / no plan | 13.7% / 5 | 12.8% / 5 | unchanged |
| Two-plant synthetic: non-P2 failures (combo-days) | 0 | 32 | new: C1/C2 miss chiller derating and over-use the dry plant |
| Water-value response curve: tower water cut ($0 → $50/m³), synthetic | 38–61% at 60–85 kWh/m³ | 45–61% at 59–76 kWh/m³ | similar |
| Water-value response curve: NYC | 29–50% at 58–64 kWh/m³ | 45–57% at 54–62 kWh/m³ | larger cut, similar price |
| Smaller tower (75% → 25% capacity) | 26–32 kWh/m³ | 61–65 kWh/m³ | dry plant costs more electricity per m³ saved |
| C2 vs C3 decomposition: decision effect on cost / water | 0.28% / 2.23% | 0.13% / 2.00% | unchanged in kind |

The water-value response curve traces the optimal plan as the scarcity price of water rises (a scarcity-price response curve). It is not a Pareto frontier: each point is optimal for one price, and points the reference finds infeasible are marked, not joined.

- **What held:** the ranking of models, P2's feasibility failures (now explained more precisely), the water models' small regret when water is priced, the free-cooling water and electricity reversals, the fan decision as a water lever, and the regret magnitudes.
- **What changed:** C2 is no longer "safe": with real chiller curves its Carnot-scaled COP under-predicts power, and it breaks the facility limit in 15 of 75 NYC scenario-days. Simple cooling models also miss a whole constraint (chiller derating), which a margin covers only indirectly and only if sized to its worst case (up to 8%). The smaller-tower trade-off now costs about twice the electricity per m³, which reverses one off-site conclusion (section 12).

## 12. Off-site water: the direction of withdrawal is conditional

Details: *Electricity-Related Off-site Water Use and Emissions.md* §4.3–4.5. If the wet-to-dry shift costs $R_{EW}$ kWh per m³ of on-site water saved, total water falls only when the grid's water intensity is below $\omega^*=1000/R_{EW}$ L/kWh: 13–18 L/kWh for consumption at $R_{EW}$ = 54–76.

- **Consumption falls in every tested case**: total (on-site + power plant) water consumption drops by 750–990 L per m³ of tower water saved, under NY average attribution and for each responding gas technology tested (EIA units, NY + ISO-NE + PJM). A responding unit with much higher consumption per kWh, or a cheaper water-saving option, could change this.
- **Withdrawal under average attribution now rises in every tested case** (+690 to +1,070 L per m³), because NY's grid withdraws 37 L/kWh, above the 18–25 L/kWh threshold for withdrawal. Before the correction, a smaller tower seemed to lower it (26–32 kWh/m³); that came from the Carnot-scaled air-cooled COP.
- **With a marginal unit, the sign depends on its cooling technology** (EIA gas units, NY + ISO-NE + PJM): dry-cooled or recirculating → withdrawal falls by 1,260–1,333 L; once-through → it rises by 12,100–17,400 L. Claims that wet-to-dry cooling *causes* a withdrawal change need to know which unit responds; the consumption claim does not.

## 13. Limitations and what is still open

- Still one simulated site, 10 days (5 synthetic, 5 NYC in May), no winter or hot-climate year; representative days for 2–3 climates are the next coverage step. Cold-weather freeze limits are not modeled.
- The water-cooled chiller curves are manufacturer data (EnergyPlus/CoolTools); the air-cooled curve is the ASHRAE 90.1-2010 baseline curve (OpenStudio Standards), a code reference rather than a specific machine. Both are more credible than Carnot scaling, but not validated. They are extrapolated from 8.9–10 °C to 12 °C chilled water (bounded by the no-extrapolation variant: −6 to −8% COP, no breakpoint moves, ranking unchanged), normalized to assumed rated COPs (6.1 wet, 2.9 air), and not compared against the simulated facility's own equipment. The tower (Braun) and the water models are unchanged; there is still no measured data-center tower data. All conclusions are relative to the simulated reference configurations.
- The HX head is a single extra pressure, not branch hydraulics.
- The tower lookup table is accurate where the plant operates (≤ 0.21 K), less so below 12% tower load in dry air (section 1).
- The water-budget solution is Lagrangian with a certified gap (section 8), not an exact constrained DP.
- Margins are calibrated on 10 days from two datasets; with 1–2 held-out failures per model, the held-out rates are indicative, not estimates. Representative days from other climates would be the real test (section 9: margins do not transfer from mild to harsh weather).
- Reference uncertainty covers four assumptions (24 combinations) and GPU power by component (±10%). Workload flexibility (deadlines, flexible share) is not varied.
- Not done (low value for the question): Modelica cross-validation, dry free-cooling on/off control (dominant by construction: coil fans 0.02 kW/kW vs chiller ≥ 0.12 kW/kW, no water), more model variants.

## Reproduce

```
python cooling_sim.py [--real] [--tower-only] [--joint-tower]     # main runs (8 combinations of flags) and --real --sweep
python robustness_experiments.py physics | budget syn | budget nyc | margin .25 | margin .5 | margin .75 | phase | refvar | refcomb
python robustness_experiments.py grid .1 | grid .05 | grid .02 | wmargin | pmargin | tmargin | tablecheck | diagnose
python robustness_figs.py
python test_tower_modes.py
```
