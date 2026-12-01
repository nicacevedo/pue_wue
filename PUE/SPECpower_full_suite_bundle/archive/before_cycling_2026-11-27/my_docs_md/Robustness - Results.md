# Robustness: corrected reference and stress tests

**Question.** Do the main findings come from the physics, or from one assumed reference (P3-W0-C3) at one tight set of limits? This document (1) corrects the reference where the earlier reviews found it was weak, (2) re-runs every experiment, and (3) stress-tests the conclusions against the reference (one assumption and several at once), the limits, the decision grid and a hard water budget, and (4) tests safety margins on days they were not chosen on.

Code: `cooling_sim.py` (model), `robustness_experiments.py` (R1–R8), `robustness_figs.py` (figures, tables). Tables: [Robustness_figs/robustness_tables.md](../Robustness_figs/robustness_tables.md). Snapshot of everything before these changes: `archive/before_reference_fix_2026-11-27/`.

## Key findings

1. **The reference chiller was too efficient at low lift, and its staging rule was wrong.** With measured manufacturer curves (same rated COP), full-load COP at the 18 °C condenser floor is 9.5, not 13.4; least-power staging removes the 8–10% power drops that sequential staging produced. Totals move little (PUE changes by 0 to +0.04), but the model is now physically plausible, and every test passes.
2. **The free-cooling findings survive, the electricity reversal in a narrower band.** Free cooling still raises total cooling electricity just below its limit (11.1–12.1 °C, was 10.4–12.1 °C) and still uses more water above ≈ 3.7 °C. 70 kPa of plate-HX pumping moves the reversal back by 0.6 K, so hydraulics matter as much as the chiller curve there.
3. **Among feasible plans and the references tested, the ranking of models is stable; feasibility is not.** Across 7 one-at-a-time and 24 combined reference configurations, the cost ranking of the 39 combinations agrees with the base one (Spearman 0.96–1.00 over all plans; 0.91–1.00 over plans feasible under both references). Feasibility is dominated by IT power: GPU power +5% breaks 344–361 of 390 plans, +10% all of them; −5% leaves 1, unless the chillers are constant-speed (73). When few plans are feasible, regret comparisons cover different plans (max regret falls from 6.8% to 0.6%), so they should not be read as "the models got better".
4. **Failures are not an artifact of tight limits or a coarse grid.** P2 fails on all 10 days at every power limit (2.45–3.0 MW) and capacity (1.1–1.5× peak), and a finer split grid adds failures. Using the dry plant saves water, so the optimizer fills it to whatever capacity exists: where using a resource pays, headroom is chosen by the optimizer, not set by the design.
5. **A margin works when it is larger than the error at the binding limit, and that error can be large.** 2% removes all of P2's failures (median cost 0.06% on the NYC sweep). C2 needs 6% and C1 2% on the 10 two-plant days (base limits), but their hot-dry failure grows to 6.8–8.0% when the power limit is loose, because C1/C2 do not model chiller derating. A margin, or a conservative capacity rating, can stand in for missing physics only if it is sized to the worst case of that physics.
6. **Water-model accuracy matters once water is a constraint.** Under a hard daily budget, W1–W4, whose decisions cost ≤ 0.4% when water was only priced, break the budget in 51–100% of plans, by up to 53% (W1) and 15% (W4). Plans within budget still cost ≤ 0.27% more. The budget solutions are certified within 0.22% of optimal.
7. **Water budgets need margins of 12.5–20%, and they must be tested on days they were not chosen on.** Removing every violation takes 15% for W4 (its worst case, not its 6–7% bias), 12.5% for W3, 20% for W2; W1 needs more than 20%. Margins chosen on 9 days and tested on the 10th still fail once each for W3 and W4 (1 of 37), at a median cost of 0.10–0.13%. Margins chosen on the five mild NYC days fail on 9–16 of 17 synthetic cases: **a margin transfers from harsh weather to mild, not the reverse.**
8. **The common mechanism:** in the objective only error *differences* between plans matter; at a binding constraint the error *level* matters relative to the headroom. Where using the resource pays, the optimizer drives that headroom to zero. The fidelity a model needs depends on whether its output enters the objective or a constraint.
9. **Off-site withdrawal has no fixed sign.** Moving heat from the tower to the dry plant lowers total water consumption for every responding generator tested. Total withdrawal falls unless the responding gas unit is once-through, in which case it rises by an order of magnitude more than the on-site saving.

---

## 1. What changed in the reference

| Change | Before | Now | Why |
|---|---|---|---|
| Chiller efficiency (C3) | rated COP × Carnot ratio; COP 13.4 at the 18 °C condenser floor | manufacturer curves (EnergyPlus `Chiller:Electric:EIR`), same rated COP 6.1; COP 9.5 at 18 °C, full load | the Carnot ratio overstated low-lift COP; 160 real chillers have median 9.0 there |
| Part load | one generic EIR(PLR), 0.25 minimum | the machine's own EIRFPLR, 0.10 minimum (wet), 0.25 (air) | matched curves are meant to be used together |
| Staging | add a chiller only when the others are full | the number of chillers with the least power | the old rule made power *fall* when a chiller staged on (8–10% steps) |
| Chiller capacity | fixed | derates with condenser-side temperature (CAPFT), nameplate at 29.4 °C water / 35 °C air | feasibility results sit on capacity limits |
| Condenser-water limit | 32 °C, but the 4 K default was exempt | hard limit for every option while a chiller runs | equipment limit |
| Frontier | no feasibility record; silent fallback when no split was feasible | flags hours with no feasible split and reference violations | correctness |
| Convergence check | chosen operating points only | every option evaluated (all hours, splits, modes, approaches), on the quantities the physics uses | the optimizer compares all options |
| Sensitivities added | – | plate-HX pump head (0–70 kPa), planning margin, total capacity, split resolution, combined reference uncertainty, water-budget margins tested on held-out days | stress tests below |

C1 and C2 are unchanged: they use only the rating (constant COP; Carnot-scaled COP). They do not know the chillers' capacity derating or the condenser limit, which is part of their simplification. Equations: *Chiller to Flow to Heat to Power.md* §6; *Summary* appendix A.1. Verification: `test_tower_modes.py` (13 new checks, all pass: rated COP reproduced exactly, least-power staging never above the old rule, compressor power continuous and nondecreasing in load, capacity derates above design, the 32 °C limit binds, HX head raises pump power only in free-cooling hours); balance checks pass on every day; the largest last-pass change over all options is ≤ 0.002 K.

## 2. R1 · The corrected chiller

<img src="../Robustness_figs/R1_chiller_curves.png" width="100%">

*Fig. R1. (a) Full-load COP vs water entering the condenser, 12 °C chilled water, all curves normalized to COP 6.1 at the AHRI rating. (b) Plant COP vs load at 25 °C: sequential staging (dotted, and the previous model in orange) has saw-teeth; least-power staging is smooth. (c) Available capacity / nameplate.*

| Full-load COP at 12 °C chilled water | 18 °C | 25 °C | 31 °C |
|---|---:|---:|---:|
| previous C3 (Carnot-scaled) | 13.4 | 9.1 | 7.2 |
| corrected C3: Trane CVHE variable-speed | 9.5 | 7.7 | 6.6 |
| variant: York YT constant-speed | 9.4 | 7.6 | 6.4 |
| 160 EnergyPlus chillers, median (25–75%) | 9.0 (8.4–9.9) | 7.7 (7.1–8.3) | 7.2 (6.6–8.0) |

- **At low lift the previous chiller was about 40% too efficient at full load** (13.4 vs 9.0–9.5). At part load the variable-speed machine reaches COP ≈ 12 at 18 °C, so the earlier "COP ≈ 13 is too high" holds at full load but much less at part load.
- **Staging was the larger modeling error.** With sequential staging, plant COP falls by up to 20% as the running chillers load up, then jumps back when the next one starts (Fig. R1b). Least-power staging removes the saw-teeth: at 60% load and 25 °C, plant COP is 9.45 (vs 8.73 sequential, same curve).
- **Capacity changes with weather.** The air-cooled plant has 11% more chiller capacity than nameplate at 25 °C dry-bulb and 7.5% less at 41 °C (the hot-dry day's peak). The wet chillers lose 4% at 31 °C condenser water.

## 3. R2 · Does free cooling still raise electricity in some weather?

<img src="../Robustness_figs/R2_free_cooling.png" width="100%">

*Fig. R2. Free cooling on vs off, C3 + W0, 60% load, dry-bulb = wet-bulb + 5 K. (a) Net electricity saved (compressor saved − extra fan − extra pump). (b) Tower water.*

| Case | HX costs net electricity from | Net saved at 5 / 8 / 10 °C (W/kW) | Water at 8 °C | Break-even water price at 8 / 10 °C ($/m³) |
|---|---:|---:|---:|---:|
| previous reference | 10.45 °C | 46.6 / 24.7 / 4.5 | +5.4% | 38 / 6 |
| **corrected reference** | **11.10 °C** | **62.5 / 31.9 / 11.3** | **+4.6%** | **57 / 17** |
| constant-speed chiller | 11.05 °C | 74.1 / 39.4 / 13.0 | +3.8% | 85 / 21 |
| corrected + HX head 35 kPa | 10.80 °C | 59.7 / 29.0 / 8.4 | +4.9% | 50 / 12 |
| corrected + HX head 70 kPa | 10.55 °C | 57.0 / 26.1 / 5.4 | +5.1% | 43 / 8 |

The HX is useful up to ≈ 12.1 °C in every case.

- **Both reversals survive the correction, the electricity one in a narrower band.** Free cooling raises total cooling electricity only between 11.1 and 12.1 °C (1.0 K, was 1.65 K). Above ≈ 3.7 °C it still uses more water (+4.6% at 8 °C). Real chillers make the compressor saving larger, so the electricity reversal shrinks, but the fan penalty does not depend on the chiller, so it does not disappear.
- **HX pumping matters at the margin.** 70 kPa of plate-HX head moves the reversal back to 10.6 °C and halves the net saving at 10 °C (11.3 → 5.4 W/kW). It is comparable to the effect of the chiller curve, so branch hydraulics would be the next physical detail worth adding *if* partial free cooling becomes a headline result.
- **The decision rule changes in price, not in form.** The break-even water price at 8 °C rises from \$38 to \$57/m³, so at the base \$13.5/m³ the reference keeps free cooling on over a wider band.

## 4. R6 · Do the conclusions depend on the chosen reference?

The same 39 plans (two-plant, 10 days, made once with the base assumptions) are scored against seven reference configurations, each changing one thing. The reference re-solves its own optimum under each configuration. Rank agreement is measured two ways, because different references exclude different plans: over **all plans** (cost ranking, feasibility ignored) and over **plans feasible under both** references (the same plans on both sides).

<img src="../Robustness_figs/R6_reference_variants.png" width="100%">

*Fig. R6. (a) Failed plans (no plan, or a limit broken under that reference). (b) Largest regret among feasible plans.*

| Reference | Failed plans (of 390) | Worst violation, median / max | Spearman vs base: all plans / feasible under both | Max regret, feasible plans (%) |
|---|---:|---:|---:|---:|
| base (corrected) | 170 | 0.9% / 9.0% | 1 / 1 | 6.78 |
| chiller: Carnot COP (previous) | 132 | 0.9% / 9.0% | 0.99 / 0.99 | 6.74 |
| chiller: constant speed | 240 | 1.0% / 17.8% | 1.00 / 1.00 | 7.02 |
| HX head +50 kPa | 175 | 0.9% / 9.0% | 1.00 / 0.99 | 7.00 |
| water: W4 (measured tower) | 170 | 0.9% / 9.0% | 0.98 / 0.99 | 6.73 |
| GPU power +10% | 390 | 6.7% / 16.2% | 0.96 / – (none feasible) | – |
| GPU power −10% | 1 | 1.8% | 0.99 / 1.00 | 6.89 |

- **Among feasible plans and the references tested, which models are worse does not depend on the reference** (Spearman 0.96–1.00 over all plans, 0.99–1.00 over plans feasible under both). C1 stays the costliest (max regret 5.6–5.9%), then C2 (3.0–3.3%), P1 (0.8–1.5%), the water models (≤ 0.4%). Under GPU +10% no original plan is feasible, so there is no feasible ranking to compare, only the cost ranking.
- **Feasibility depends on the reference, and mostly on IT power.** If GPU power is really 10% higher than assumed (the size of the unseen-job error, 11.5%), every one of the 390 plans breaks the 2,550 kW limit, by 0.7–16% (median 6.7%), though the reference itself can re-plan feasibly. If it is 10% lower, only one plan fails, and **P2's ten failures disappear**: P2's failures are a headroom effect, not a property of P2.
- **Most failures are small.** The median worst violation is ≈ 0.9% of a limit (about 13 kW), except under the GPU +10% reference. The constant-speed chiller (less efficient at part load, different capacity curve) adds failures for almost every model, including the base reference's own plan on 5 of 10 days, by 0.3–0.8% of the power limit.
- **The water reference barely matters**, as before: W4 instead of W0 as the reference changes no failure and ≤ 0.15 points of regret.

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

- **IT power dominates feasibility; the chiller curve is second; HX head and water reference barely matter.** ±5% of GPU power moves the failed plans from 37 to 353 of 390, more than any cooling assumption.
- **Errors compound.** GPU −5% alone looks safe (1 failure with variable-speed chillers), but with constant-speed chillers 73 plans fail, all of them C1 or C2 combinations (mild, shoulder and NYC days). Testing one assumption at a time would have missed this.
- **The ranking holds among the plans that can be compared.** Spearman vs base is 0.96–1.00 over all plans and 0.91–1.00 over plans feasible under both. The lowest values (0.91) are under constant-speed + W4 + GPU +5%, where only 29 plans remain feasible.
- **Under GPU +5% only conservative plans survive.** The 29–46 feasible plans come from P1 (which over-predicts power) and a few C1 plans; max regret among them falls from 6.8% to 0.6–3.4%. That is selection, not better models: regret comparisons over different feasible sets are not comparable, and over-prediction acts as insurance when the binding quantity is uncertain.

## 5. R5 · Are failures specific to the tight limits?

The 2,550 kW limit was chosen as about the least that kept all models feasible, so the earlier failures could be an artifact of a tight design. Here the facility power limit (2.45–3.0 MW) and the total cooling capacity (1.1–1.5 × peak heat, half wet, half dry) are swept; 10 days each, two-plant.

<img src="../Robustness_figs/R5_phase.png" width="100%">

*Fig. R5. Failed plans (of 10 days) for one simplified layer at a time; second line: worst violation, % of the broken limit. P3-W0-C3 (not shown) and W3 never fail; the reference has a plan in every cell.*

- **Generous limits do not remove P2's failures: it fails on all 10 days in every cell**, by 0.3–1.0% of a limit. Its broken limit is always the dry plant's capacity, with all the heat sent to the dry plant (s = 0): the dry plant uses no water, so the optimizer fills it to whatever capacity is installed. **Headroom is chosen by the optimizer, not set by the design**: a capacity that is cheap to use binds however large it is, and a model that under-predicts the load on it breaks it.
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
- **C2's error is larger than any margin tested.** All its violations are on the facility power limit: its Carnot-scaled COP for the air-cooled chillers is far too optimistic in mild weather (8.3 vs 5.2 at 10 °C dry-bulb, Fig. R1), so in the 32 violated hours it under-predicts facility power by 53–149 kW (up to 6% of the limit), more than the 25–136 kW of headroom it planned. A 3% margin halves the worst violation (3.5% → 0.6%) but does not remove it on this sweep; on the 10 two-plant days, 6% does (section 9). A margin fixes a known bias cheaply; it can also cover a missing physical effect, but only if sized to that effect's worst case, which a simple model cannot tell you.
- **Over-prediction gives the opposite failure.** C1 never breaks a limit, but a margin makes it find no plan more often (5 → 25 of 75): false infeasibility.
- **The price of a margin, for a model that does not need one**, is the shadow price of the limit: 2% costs W3 and P1 up to 1.0–1.6% (median ≈ 0), 3% up to 1.2–1.9%.

## 7. R7 · Is the 10% wet/dry split grid too coarse?

P2's violations are ≈ 1% of the dry plant's capacity, while the wet/dry split moves in 10-point steps, so the failures could be a grid artifact. The NYC sweep was re-solved with steps of 10, 5 and 2% (reference re-solved on each grid).

| Split step | P2: plans breaking a limit (of 75) | P2: worst violation | P1: regret median / max | Reference cost vs the 10% grid |
|---|---:|---:|---:|---:|
| 10% | 51 | 0.97% | 0.24 / 1.28% | – |
| 5% | 51 | 0.97% | 0.24 / 1.16% | −0.25% |
| 2% | **55** | **1.34%** | 0.29 / 1.03% | −0.33% |

- **A finer grid does not remove P2's failures; it adds some.** With finer control the optimizer gets even closer to the dry plant's capacity, so the same ≈ 1% under-prediction breaks it at least as often. This is the mechanism of section 10, not a discretization artifact.
- **The 10% grid costs the reference only 0.25–0.33%**, and regrets move by ≤ 0.25 points. The conclusions do not depend on the split resolution.

## 8. R3 · Hard water budget: when does water-model accuracy matter?

So far water entered only the cost, and the water model barely mattered (regret ≤ 0.4%). Here it becomes a hard daily limit. Two-plant, 10 days, P3-Wj-C3 (j = 0…4), budget $B$ = 90/80/70/60% of the reference's water when water has no scarcity value (tariffs only):
$$\min_{d}\ \sum_t c_{e,t}P^{fac}_t(d)+c_{wd}W^{wd}_t(d)+c_{dis}W^{dis}_t(d)\qquad\text{s.t.}\qquad \sum_t \widehat W^{cons}_t(d)\le B$$
with $\widehat W$ the model's own prediction. **Method:** Lagrangian relaxation, $L(\mu)=\min_d\big[J(d)+\mu(\widehat W(d)-B)\big]$, solved by the existing DP with $\mu$ as the water price (41-point grid, then 8 bisection steps). The plan reported is the cheapest one found that meets the budget; $\max_\mu L(\mu)$ is a lower bound on the true constrained optimum, so the **dual gap** (cost − bound)/cost certifies how far from optimal it can be. A price sweep alone would not, because the problem is discrete (the reviewer's point); with the bound it is checked: **the largest gap is 0.22%** (median < 0.01%). Plans are complete decisions (jobs, split, HX mode, approach) scored with W0. On the cold day the reference cannot go below 90% (the dry plant is already full), so budgets ≤ 80% cover 9 days.

<img src="../Robustness_figs/R3_water_budget.png" width="100%">

*Fig. R3. (a) Water the plan actually uses (W0) vs the budget it was planned for (median, min–max over days). (b) Share of plans that break the budget. (c) Regret of the plans that stay within it; W4 has none.*

| Water model in the optimizer | Predicted / actual water (median) | Plans that break the budget | Worst overshoot | Regret within budget (max) |
|---|---:|---:|---:|---:|
| W0 (= reference) | 100% | 0 of 37 | never over | 0 |
| W1 heat only | 96–97% | 20 of 36 (synthetic 100%, NYC 20%); 1 day no plan | +53% (hot-dry) | 0.11% |
| W2 + additive weather | 97–99% | 26 of 37 | +20% | 0.21% |
| W3 heat × weather | 99.2–99.6% | 19 of 37 | +11% | 0.27% |
| W4 measured tower + fan | 93–94% | 36 of 36; 1 day no plan | +15% | – |

- **With water as a constraint, every simplified water model breaks the budget on many days, the same models whose decisions were nearly free when water was only a price.** The mechanism is the one of section 10: the optimizer spends the budget to the last liter, so the model's level error on that day becomes the overshoot.
- **Bias predicts the failure rate, spread predicts the size.** W4 is 6–7% low on every day (fitted on a smaller pilot tower, after the 1.119 normalization), so it breaks the budget every time, by 2–15% (median 5–6%). W3 is nearly unbiased on average but its error changes sign between days, so it breaks about half the time, by up to 11%. W1 ignores weather: in hot-dry air it predicts 37 m³ for a plan that uses 57 m³.
- **Cost accuracy is not the issue.** Plans that stay within budget cost at most 0.27% more than the reference's. As with P2 and power, the fix is a margin sized to the worst error at the binding constraint, or a better level estimate, not a better marginal (per-kWh) estimate. W4's typical bias (6–7%) is not enough: its worst overshoot (15%) needs $0.15/1.15=13\%$. Section 9 measures the margins directly.

## 9. R8 · Safety margins, chosen on some days and tested on others

Sections 6 and 8 show that a margin fixes a constraint failure when it exceeds the error at the binding limit. Two questions remain: how large must it be, and does a margin that removes every violation on the days used to choose it also work on a new day? Each model plans to $(1-m)\times$ every limit (power and capacities, R8b) or $(1-m)\times$ the daily water budget (R8a), and the plan is scored against the true limit with the reference. Two-plant, 10 days (5 synthetic, 5 NYC); water: 4 budget levels per day (90–60%, 37 cases); power: base limits (2,550 kW, 1.2× capacity).

**Calibration rule.** The margin is the smallest grid value with no violation on the calibration days. Three tests:
- **in-sample:** chosen on all 10 days, scored on the same days (zero violations by construction; what "eliminating all observed violations" means);
- **leave-one-day-out:** chosen on 9 days, scored on the 10th, repeated for each day;
- **cross-dataset:** chosen on the synthetic days, scored on NYC, and the reverse.

<img src="../Robustness_figs/R8_margins.png" width="100%">

*Fig. R8. Top: water budget (W1–W4). Bottom: power and capacity limits. (a, d) Plans that break the limit; (b, e) no plan found (false infeasibility); (c, f) median regret of plans within limits, vs the reference's plan at the true limit.*

| Model | Broken at m = 0 | Margin, in-sample | Leave-one-day-out: margins / held-out broken | Held-out regret, median / max | Synthetic → NYC | NYC → synthetic |
|---|---:|---:|---:|---:|---:|---:|
| **Water budget** (of 37) | | | | | | |
| W1 heat only | 20 | > 20% | none ≤ 20% works | – | – | 5%: 16 of 17 broken |
| W2 + additive weather | 26 | 20% (3 no plan) | 20% / 0 | 0.26 / 1.59% | 20%: 0 of 20 | 5%: 10 of 17 |
| W3 heat × weather | 19 | 12.5% | 10–12.5% / **1** | 0.10 / 0.61% | 12.5%: 0 of 20 | 2.5%: 12 of 17 |
| W4 measured tower + fan | 36 | 15% | 12.5–15% / **1** | 0.13 / 0.33% | 15%: 0 of 20 | 7.5%: 9 of 17 |
| **Power and capacity** (of 10) | | | | | | |
| P2 quadratic IT power | 10 | 2% | 2% / 0 | 0.17 / 0.47% | 2%: 0 of 5 | 2%: 0 of 5 |
| C1 constant COP | 2 | 2% | 1–2% / **1** | 2.08 / 5.63% | 2%: 0 of 5 | 0%: 2 of 5 |
| C2 weather COP | 4 | 6% | 4.5–6% / **1** | 0.35 / 3.12% | 6%: 0 of 5 | 0%: 4 of 5 |
| P1, W3 | 0 | 0% | 0% / 0 | ≤ 0.31 / 0.80% | 0% | 0% |

- **Water budgets need large margins, set by the worst case, not the bias.** W4 is 6–7% low on average, but removing every violation takes 15% (12.5% leaves one, by 0.8%), as $m\ge e/(1+e)$ predicts for its 15% worst overshoot. W3 needs 12.5%, W2 20% (with 3 days of false infeasibility), and W1 more than 20%: in hot-dry air it predicts 37 m³ for 57 m³, which needs $m\ge35\%$. The cost is small: 0.1–0.3% median.
- **In-sample "zero violations" overstates reliability.** Chosen on 9 days, the margins still fail once on the held-out day for W3, W4, C1 and C2 (1 of 37 water cases, 1 of 10 power days), as the $n/(n+1)\approx90\%$ coverage argument of section 10 allows. A deployed margin needs an explicit allowance for days unlike the calibration set.
- **A margin transfers from harsh weather to mild, not the reverse.** Chosen on the synthetic days (which include hot-dry and hot-humid days), every margin also works on NYC. Chosen on the five mild NYC days, they fail on 9–16 of 17 synthetic water cases, and C1/C2 get no margin at all (they never fail in NYC) and then fail on 2–4 of 5 synthetic days. The calibration days must include the binding conditions.
- **Margins have two costs and are not always monotone.** Beyond the error, a margin buys false infeasibility: C1 finds no plan on 4 of 10 days at 6% and on all 10 at 8%; P1 on 5 at 8%. And a margin changes the plan, not only its slack: at 2%, C2's new plans break the power limit on three NYC days that passed at 0% (by 0.1–0.2%), so its failures go 4 → 6 before falling to 0 at 6%.
- **The power and water results are the same mechanism.** P2's ≈ 1% under-prediction needs 2% (on this grid); C2's power under-prediction of up to 6% of the limit needs 6%; W4's 15% overshoot needs 13–15%. Where the error is small and stable (P2), a margin is a cheap fix; where it is large or changes with the weather (W1, C1/C2's derating), the margin must be sized on the worst conditions, which only a better model or measured data reveals.

## 10. The common mechanism: objective vs constraint

Let a model predict $\hat C(d)$ and $\hat g(d)$ for a plan $d$, with errors $\delta(d)=\hat C(d)-C(d)$ in the objective and $\varepsilon(d)=g(d)-\hat g(d)$ in a constrained quantity (power, cooling load, water) with limit $G$.

- **In the objective, only differences of the error between plans matter.** With exact optima over the same feasible set,
$$C(\hat d^*)-C(d^*)\;\le\;\max_d\delta(d)-\min_d\delta(d).$$
A constant bias ($\delta(d)=\delta_0$) costs nothing. This is why W1–W4, whose level errors are 2–36%, have regret ≤ 0.4%: their intercepts are the same for every candidate plan.
- **In a constraint, the level of the error at the binding point matters, with its sign.** The plan satisfies $\hat g(\hat d)\le G$; it is infeasible when
$$\varepsilon(\hat d)\;>\;G-\hat g(\hat d)\;=\;H(\hat d)\quad(\text{headroom}).$$
- **The optimizer removes headroom only where using the resource pays.** With $\lambda\ge0$ the constraint's shadow price, optimality gives $\lambda\,H(\hat d)=0$. If more of the resource lowers cost ($\lambda>0$), the plan sits at $H\approx0$ (up to the decision grid) and any under-prediction there breaks the limit (P2: $\varepsilon\approx$ 7 kW, $H\le$ 1.5 kW; GPU +10%: every plan). If it does not ($\lambda=0$), the slack is whatever the plan leaves, and errors smaller than it do nothing. This is why the dry plant's capacity binds at every size tested (it saves water, section 5), while the facility power limit binds, and C2 fails on it, only when it is tight.
- **A margin $m$ trades the two.** Planning with $\hat g\le(1-m)G$ guarantees feasibility when $\varepsilon\le mG$, at a first-order cost of $\lambda\,mG$. For a relative error, true $=(1+e)\times$ predicted, it needs $m\ge e/(1+e)$: covering W4's worst overshoot of 15% takes 13%, not its typical bias of 6–7%.
- **A margin chosen from data covers the errors seen, not future ones.** If the day-to-day errors are exchangeable, the margin that removes every violation on $n$ calibration days covers a new day with probability about $n/(n+1)$ (90% for $n=9$); if the new day is unlike the calibration days, there is no such bound. Section 9 tests this by choosing margins on some days and scoring them on others.

This is the predict-then-optimize distinction (Elmachtoub & Grigas, *Smart "Predict, then Optimize"*, Management Science 2022) and the optimizer's curse (Smith & Winkler, Management Science 2006) applied to physical layers. **The required fidelity of a model depends on how its output enters the problem: the objective needs differences right, a binding constraint needs levels right relative to the headroom.**

| | Objective (cost) | Binding constraint (limit, budget) |
|---|---|---|
| What must be accurate | cost *differences* between candidate plans | the predicted requirement near the limit (its level and sign) |
| Can a systematic bias be harmless? | yes, if it is the same for every plan | no, if it under-predicts |
| Consequence of error | regret (here ≤ 0.4% for W1–W4, ≤ 6.8% for C1) | infeasibility (P2, C2; W1–W4 under a budget: 51–100%) |
| Remedy | better *relative* predictions | calibration, a margin sized to the error, or the missing physics |

## 11. What changed in the earlier results

Every main run was repeated with the corrected reference (8 flag combinations, the 75-scenario NYC sweep, all figure scripts). Full before/after tables: [robustness_tables.md](../Robustness_figs/robustness_tables.md), section R0.

| Result | Previous reference | Corrected reference | Conclusion |
|---|---|---|---|
| PUE, tower-only (synthetic / NYC) | 1.017–1.140 / 1.078–1.105 | 1.017–1.139 / 1.091–1.119 | unchanged / slightly higher (lower COP at low lift) |
| PUE, two-plant (synthetic / NYC) | 1.17–1.38 / 1.25–1.30 | 1.17–1.40 / 1.28–1.34 | slightly higher (air-cooled curve) |
| C2 energy error, tower-only | −2.4 to +1.1% | −3.2 to +1.3% | C2 now mostly under-predicts (Carnot COP optimistic) |
| Max regret, 36 tower-only combinations (re-pick) | 0.44% | 0.53% | unchanged: tower-only model choice barely matters |
| Free cooling raises electricity | 10.4–12.1 °C | 11.1–12.1 °C | survives, narrower |
| Fan decision (approach chosen hourly), water synthetic / NYC | −5.3% / −1.2% | −6.2% / −1.7% | slightly larger |
| NYC sweep: P2 plans breaking limits | 45 of 75 (all P2 combos 35–59) | 51 of 75 (all P2 combos 35–73) | survives |
| NYC sweep: C2 plans breaking limits | 0 of 75 | **15 of 75** | new: C2's air-cooled COP is too high (section 6) |
| NYC sweep: C1 max regret / no plan | 13.7% / 5 | 12.8% / 5 | unchanged |
| Two-plant synthetic: non-P2 failures (combo-days) | 0 | 32 | new: C1/C2 miss chiller derating and over-use the dry plant |
| Frontier: tower water cut ($0 → $50/m³), synthetic | 38–61% at 60–85 kWh/m³ | 45–61% at 59–75 kWh/m³ | similar |
| Frontier: NYC | 29–50% at 58–64 kWh/m³ | 45–57% at 54–62 kWh/m³ | larger cut, similar price |
| Smaller tower (75% → 25% capacity) | 26–32 kWh/m³ | 61–65 kWh/m³ | dry plant costs more electricity per m³ saved |
| C2 vs C3 decomposition: decision effect on cost / water | 0.28% / 2.23% | 0.13% / 2.00% | unchanged in kind |

- **What held:** the ranking of models, P2's feasibility failures (now explained more precisely), the water models' small regret when water is priced, the free-cooling water and electricity reversals, the fan decision as a water lever, and the regret magnitudes.
- **What changed:** C2 is no longer "safe": with real chiller curves its Carnot-scaled COP under-predicts power, and it breaks the facility limit in 15 of 75 NYC scenario-days. Simple cooling models also miss a whole constraint (chiller derating), which a margin covers only if sized to its worst case (up to 8%). The smaller-tower trade-off now costs about twice the electricity per m³, which reverses one off-site conclusion (section 12).

## 12. Off-site water: the direction of withdrawal is conditional

Details: *Electricity-Related Off-site Water Use and Emissions.md* §4.3–4.5.

- **Consumption falls in every tested case**: total (on-site + power plant) water consumption drops by 750–990 L per m³ of tower water saved, under NY average attribution and for each responding gas technology tested (EIA units, NY + ISO-NE + PJM). A responding unit with much higher consumption per kWh, or a cheaper water-saving option, could change this.
- **Withdrawal under average attribution now rises in every tested case** (+690 to +1,070 L per m³), because NY's grid withdraws 37 L/kWh and each m³ saved costs 54–75 kWh. Before the correction, a smaller tower seemed to lower it (26–32 kWh/m³); that came from the Carnot-scaled air-cooled COP.
- **With a marginal unit, the sign depends on its cooling technology** (EIA gas units, NY + ISO-NE + PJM): dry-cooled or recirculating → withdrawal falls by 1,260–1,333 L; once-through → it rises by 12,100–17,400 L. Claims that wet-to-dry cooling *causes* a withdrawal change need to know which unit responds; the consumption claim does not.

## 13. Limitations and what is still open

- Still one simulated site, 10 days (5 synthetic, 5 NYC in May), no winter or hot-climate year; representative days for 2–3 climates are the next coverage step. Cold-weather freeze limits are not modeled.
- The chiller curves are manufacturer data (EnergyPlus/CoolTools, ASHRAE 90.1): more credible than Carnot scaling, but not validated. They are extrapolated from 8.9–10 °C to 12 °C chilled water, normalized to assumed rated COPs (6.1 wet, 2.9 air), and not compared against the simulated facility's own equipment. The tower (Braun) and the water models are unchanged; there is still no measured data-center tower data. All conclusions are relative to the simulated reference configurations.
- The HX head is a single extra pressure, not branch hydraulics.
- The water-budget solution is Lagrangian with a certified gap (section 8), not an exact constrained DP.
- Margins are calibrated on 10 days from two datasets; with one held-out failure per model, the held-out rates are indicative, not estimates. Representative days from other climates would be the real test (section 9: margins do not transfer from mild to harsh weather).
- Reference uncertainty covers four assumptions (24 combinations). Workload flexibility (deadlines, flexible share) and GPU job mix beyond ±5–10% of power are not varied.
- Not done (low value for the question): Modelica cross-validation, dry free-cooling on/off control (dominant by construction: coil fans 0.02 kW/kW vs chiller ≥ 0.12 kW/kW, no water), more model variants.

## Reproduce

```
python cooling_sim.py [--real] [--tower-only] [--joint-tower]     # main runs (8 combinations of flags) and --real --sweep
python robustness_experiments.py physics | budget syn | budget nyc | margin .25 | margin .5 | margin .75 | phase | refvar | refcomb | grid .1 | grid .05 | grid .02 | wmargin | pmargin
python robustness_figs.py
python test_tower_modes.py
```
