# Independent PUE–WUE reference audit

Archived 2026-12-10. The original audit phases were conducted before repository access was available. Access via the GitHub connector was established on 2026-12-10; baseline main commit: 277f756b81953ce8e701ebf18251286f16d98861. This directory is separate from the project's existing implementation, experiment register and slides. No claim is made that those have been validated by these reference tests.

| Phase | Experiments | Scope |
|---|---|---|
| [I](phase1/README.md) | A01–A07 | SPECpower interpolation, heat and water balance, grid factors, water regressions, scheduling and ratio accounting |
| [II](phase2/README.md) | A08–A10 | Chiller curves, 250 synthetic scheduling scenarios with 84 feasible schedules each, cooling-specific grid factors |
| [III](phase3/README.md) | A11–A14 | Integrated economizer, psychrometric evaporation, grid-factor and average/marginal ranking sensitivity |

The [combined source register](phase3/source_register_combined.tsv) has 109 entries (papers, manuals, datasets and other documentation, not necessarily distinct peer-reviewed papers). Each row records review depth. The [verification checklist](phase1/audit_checklist.md) contains 20 proposed implementation gates. Most tests use synthetic scenarios or manufacturer-derived curves rather than raw facility measurements. Scope 2 strictly refers to purchased-energy GHG emissions; indirect operational water is an analogous separately labeled footprint.

## Reproduce

From the repository root, use Python 3:
```sh
python independent_reference_audit/phase1/reference_checks.py
python -m pip install numpy
python independent_reference_audit/phase2/checks.py
python independent_reference_audit/phase3/checks.py
```
These scripts write results next to themselves. Numerical reproducibility may vary slightly by Python/NumPy/BLAS version, including tie-breaking in phase II.

## Current priorities

1. Map the checklist to the current repository's equations, code, slides and data; distinguish existing features from actual gaps.
2. Validate air-cooled chiller, dry cooler, pump, CRAH and GPU/CPU power models using equipment-specific curves and telemetry.
3. Replay aligned historical weather, prices, electricity mix and production job traces; compare absolute and incremental objectives and enforce fixed installed capacity.
4. Test model ablations, forecast uncertainty and Pareto trade-offs; add complexity only if it materially improves feasibility, prediction or decision regret.
5. Preserve water consumption/withdrawal distinctions, upstream heat and electrical boundaries, feasible mixed cooling modes, and attributional versus marginal water accounting.

Future updates should record baseline commit, source provenance and review depth, explicit assumptions, code, exact results, validation status and limitations. Do not overwrite the project's canonical models or experiments based only on synthetic sensitivity checks.

## Phase IV — repository-specific tests

[Report](phase4/README.md) · [Experiment status A15–A28](phase4/experiment_status.tsv) · [Source review](phase4/source_review.tsv) · [Results](phase4/results.json) · [Balance recheck](phase4/balance_results.json) · [DP oracle](phase4/dp_results.json). The audit now uses actual repository inputs and stored results; canonical simulation execution and complete empirical validation remain open. The 109 prior source entries are retained, and this phase tracks reviewed sources separately rather than counting duplicates as new papers.

## Phase V — empirical gap closure

[Report](phase5/README.md) · [Empirical results](phase5/empirical_results.json) · [GPU meter results](phase5/wall_and_config_results.json) · [Canonical DP test](phase5/dp_results.json) · [Production trace pilot](phase5/trace_results.json) · [Source review](phase5/source_review.tsv). Direct canonical DP tested; GPU/tower/cooling measurement boundaries and remaining evidence gaps explicitly recorded. No canonical changes.

## Solver benchmark — DP vs HiGHS / Gurobi adapter

[Report](solver_benchmark/README.md) · [Matched results](solver_benchmark/summary.csv) · [Canonical equation replay](solver_benchmark/native_results.json) · [Repeated / full split tests](solver_benchmark/native_repeat_results.json) · [Synthetic stress and scale](solver_benchmark/results.json). Ten P3-W1-C1/C2 stored optima reproduced and independently certified by HiGHS; actual Gurobi runtime unavailable. Full native C3 benchmark driver provided but not executed. Hard resource-cap counterexample demonstrates why local action pruning cannot be retained unchanged under intertemporal constraints.

## Cooling-focused validation

[Report](cooling_validation/README.md) · [Component results](cooling_validation/results.json) · [Selected operating decisions](cooling_validation/decision_results.json) · [Source register](cooling_validation/source_review.tsv). 138 provisional catalog chiller points, 45 visually verified dry-cooler ratings, 165 pilot tower records and 240 selected hybrid hours. New flow, HX, glycol and freeze gates; W0 conditional transfer limitations explicitly retained. No canonical modifications or claim of complete empirical validation.


## Cooling acceptance-gate campaign II

[Cooling gates report](cooling_gates/README.md) · [22-gate matrix](cooling_gates/gate_matrix.tsv) · [Native results](cooling_gates/native_results.json) · [Extended and mode results](cooling_gates/extended_results.json) · [Staging screens](cooling_gates/staging_results.json) · [Source review](cooling_gates/source_review.tsv). Native synthetic C3 reproduced 75/75; 16-mode enumeration matches reduction. Scope-limited green only; physical measurement gates remain open. No canonical changes.

## Cooling acceptance-gate campaign III

[Report](cooling_gate3/README.md) · [22 gates](cooling_gate3/gate_matrix.tsv) · [Native CSV](cooling_gate3/native_history_results.csv) · [Stored comparison](cooling_gate3/stored_comparison.json) · [Domain stress](cooling_gate3/domain_screen_results.json) · [SOLhycool](cooling_gate3/solhycool_results.json) · [Sources](cooling_gate3/source_review.tsv). 225 further stored objectives reproduced; dry-only defect and guard; domain exclusion and same-boundary comparisons; improved conditional dry and fan fits. No canonical changes.

## Targeted G03/G05 chiller catalog-domain repair

[Report](chiller_gate4/README.md) · [Gate matrix](chiller_gate4/gate_matrix.tsv) · [Benchmark](chiller_gate4/benchmark.py) · [Catalog results](chiller_gate4/catalog_results.json) · [Native replay results](chiller_gate4/replay_results.json) · [Source review](chiller_gate4/source_review.tsv). 167 catalog pairs; 40 native day runs; 30/30 candidate days feasible in documented temperature maps. Source provenance, hydraulic/part-load, cold-weather and independent field evidence remain incomplete; canonical unchanged.

## Integrated presentation and results release — December 10, 2026

[Latest presentation and report](../PUE/JWAFS_presentation/iterations/2026-12-10/integrated_update/README.md) · [29-slide PDF](../PUE/JWAFS_presentation/iterations/2026-12-10/integrated_update/JWAFS_presentation_only.pdf) · [HTML report](../PUE/JWAFS_presentation/iterations/2026-12-10/integrated_update/JWAFS_integrated_results_updated.html) · [Exact artifact manifest](../PUE/JWAFS_presentation/iterations/2026-12-10/integrated_update/manifest.json). Consolidates all prior campaigns through `b09766b8ed787af6501ab84853d354bced018d94`; no new numerical experiments or changes to canonical models. Larger PDF/PPTX/ODP preserved as verified binary parts with reconstruction script.

## Advisor-week evidence and temporal flexibility

[Advisor briefing](advisor_week/README.md) · [Self-contained HTML evidence pack](advisor_week/advisor_evidence_pack.html) · [One-factor complexity](advisor_week/one_factor_complexity.json) · [Temporal experiments](advisor_week/temporal_results.json) · [Synthetic subhour stress](advisor_week/temporal_stress_results.json). Consolidates closest-paper reproductions, evidence classes, complexity and recoverability, physical equations and parameter provenance. New 5-min-resolution fixed-CPU training/cooling sensitivity and coarse-command stress replay; no canonical changes.

## Hydraulic fixed-point gate

[Report](hydraulic_gate/README.md) · [Results](hydraulic_gate/results.json) · [Experiment register](hydraulic_gate/experiment_register.tsv). Six normalized pressure-law cases, 6,006 synthetic points; convergence versus design-flow boundary. No measured pump validation or canonical changes.

## Historical price-only information gate

[Report](forecast_price_gate/README.md) · [Results](forecast_price_gate/results.json) · [Experiment register](forecast_price_gate/experiment_register.tsv) · [Source review](forecast_price_gate/source_review.tsv). Four held-out days, fixed 20-hour training pool, oracle versus prior-day persistence and fixed timing; isolated price proxy, not coupled simulation.

## Stored water-value response gate

[Report](pareto_response_gate/README.md) · [Results](pareto_response_gate/results.json) · [Experiment register](pareto_response_gate/experiment_register.tsv) · [Source review](pareto_response_gate/source_review.tsv). Eight stored response tables checked for within-schedule dominance and water monotonicity; no canonical changes or new empirical validation.
