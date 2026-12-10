# LB04 — independent numerical audit and operating-domain feasibility

2026-12-10. Parent main `277f756b81953ce8e701ebf18251286f16d98861` (merged PR #3). LB03 core archive SHA-256 `68f27604002bdb3c70e5cc68986a01fb0bf7329d075d63b167780b0f5d56c030`; all 49 manifest entries verified. This audit leaves original code, results, and design unchanged. It is numerical verification, not equipment validation or native literature reproduction.

## LB-F24: reproducibility and exact workload accounting

Reconstructed the complete 264-action/hour catalogue for five chains and three days, using the pinned LB03 adapter. Rescored all 47 saved policy schedules (including repeated reference optimum rows). Maximum absolute hourly power/evaporation discrepancy 4.55e-13 kW/L/h; cost discrepancy 0 USD; feasibility flags 47/47 identical. All 12 original returned plans satisfy their source constraints. All 47 satisfy unrounded cumulative batch arrivals, original 12-hour deadline inequalities, terminal 3.6 CPU-fleet-load-h and 20 training pool-hours. Rounding of cumulative arrivals in LB03 was at most 0.045746 fleet-load-h; no saved schedule exploits the relaxation. For the 0.1 grid, use floor(cumulative available work / 0.1) and ceil(cumulative due work / 0.1), tolerance 1e-8, instead of nearest rounding. Reoptimized all 15 source model-days with these stricter bounds: 12 optimal, three P1 infeasible; max cost difference vs saved source optimum 6.60e-8 USD. Therefore no change to original conclusions within the discrete workload proxy. Equal useful GPU training work remains unvalidated.

## LB-F25: quantify no-plan severity

Minimize peak P using the same installed equipment and complete workload, with and without the original water cap. Do not call this operational repair; varying grid capacity is a diagnostic of a structural limit, not a construction recommendation. P1-C1-W1 has no plan at 2550 kW even without the water cap on all three days. Minimum peak with no water limit = 2551.591919 kW in every case. With original water limits:

| Case | Water cap (m3) | Minimum peak (kW) | Relief above 2550 (kW) | Water at returned minimax plan (m3) |
|---|---:|---:|---:|---:|
| hot-dry | 34.8283 | 2551.591919 | 1.591919 | 30.0452 |
| hot-humid | 24.5892 | 2551.591919 | 1.591919 | 24.4757 |
| mild | 15.3488 | 2677.197712 | 127.197712 | 15.1488 |

Peak minima hold within the discrete numerical catalogue. Water at minimax plan is not itself minimized. In hot climates the original false-negative source feasibility is extremely close to the power limit (0.0624%); in mild weather the simultaneous water constraint raises the required peak by 4.99%. Do not infer true infrastructure requirements from P1. Keep no-source-plan status separate from repairable returned plans. Report distance to feasibility, with explicit constraints relaxed and units, not only a binary failure.

## LB-F26: operating-domain screens across all actions, not just selected plans

At 12 C CHWS screen the C3-W0 numerical action catalogue by the independent Zhang York wet 18–32 C ECWT and Carrier 30RB dry 29.44–48.89 C DB bounds. Treat branch refrigeration <=0.01 kW as inactive, exactly as LB03 event audit. Test temperature-only, temperature plus 0.15–1 PLR of the legacy selected stage, and temperature plus existence of any 1–4-unit stage at those PLRs using the *legacy* available capacity (permissive screen only). No change to legacy predicted power, capacity, pump heat, or flow. The latter is not a recalculated staging policy. These checks cannot certify equipment or imply a real plant is infeasible. The three screens happen to retain identical sets of actions in these scenarios. The legacy original C3 curves are outside their CHWS domains; this is a *new-catalog evidence screen* and not a valid replacement plant.

| Case | Numerical admissible actions (24h sum) | Retained | Min hourly actions | 20 training hours + all CPU, no water cap | Max training hours with all CPU, power cap only | Max training hours with all CPU and water cap |
|---|---:|---:|---:|---|---:|---:|
| hot-dry | 3284 | 1934 | 8 | infeasible | 14 | 12 |
| hot-humid | 3314 | 1978 | 8 | infeasible | 13 | 10 |
| mild | 3507 | 172 | 6 | infeasible | no full CPU schedule | no full CPU schedule |

All retain at least one action per hour, but none supports a whole-day full-workload schedule even before imposing the water cap. These tests expose the importance of intertemporal workload constraints when screening equipment evidence. Reducing required training hours is a diagnostic only; not admissible recovery. Missing low-ambient dry refrigeration data is a priority; independent per-unit capacity/flow maps and part-load/cycling characterization still required. Do not replace missing-domain states with zero power or treat clipping as validation. Distinguish unsupported model evidence from physical infeasibility, and reserve an unknown status for the real facility until calibrated. No actual structural design optimization, causal repair, uncertainty/multi-evaluator experiment, or switching cost added.

## Reproducibility

Use `LB03_equipment_joint_repair/LB03_core_repository.zip` from the merged registry; extract in a separate directory, verify SHA256SUMS_CORE, run `python audit.py <extracted-dir> <output-dir>` with Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3. 48 MILPs: 22 optimal, 26 proven infeasible, no timeout; max optimal relative gap 8.584e-7. All objectives and constraints are listed in script/CSV; elapsed times not expected to reproduce. Archive contains exact outputs and script; no additional third-party raw data. `schedule_audit.csv` checks all saved schedules, `strict_and_relaxation_solves.csv` records source reoptimization/peak diagnostics/domain tests, `domain_screen.csv` and `domain_hourly.csv` contain action coverage. This audit is a post-merge regression test; do not overwrite LB03.
