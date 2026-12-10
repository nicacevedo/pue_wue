# Changes recorded 2026-12-10

| Decision ID | Change / rationale | Status |
|---|---|---|
| D01 | Separate numbered reduced-order models from hyphenated author/software comparators. Preserve old IDs and definitions. | specification |
| D02 | Distinguish binary per-job state, integer allocation, continuous achieved intensity, throughput and quality. Endpoint-only legacy training comparison; no DVFS. | correction + proposed S1–S3 |
| D03 | Separate board, server, host, network and distribution electrical boundaries; prevent normalization leakage and future activity leakage. | correction / validation pending |
| D04 | Explicit H layer, coolant properties and heat capture, mass/enthalpy mixing, storage and auxiliary heat destinations. | specification |
| D05 | Wet/dry plant diagrams with economizer/chiller, loop interfaces, actual CW mixing and coupled tower/COP feedback. | presentation + proposed physical controls |
| D06 | Separate command/target from achieved state; native capacity/PLR/domains, residual convergence, local control. | pending code |
| D07 | Explicit evaporation, basin/solute, makeup/drift/leak/blowdown and source-specific returns. | specification |
| D08 | IW hierarchy, attribution vs counterfactual grid dispatch; groundwater links. | proposed |
| D09 | Level, generalization, marginal and feasibility tests; cap optimum vs price-sweep bound; fixed/recourse/repair; rolling horizon. | validation roadmap |
| D10 | Enriched original deck preserves existing results and detailed appendix; standalone framework retained as intermediate. Intro unsupported universal prompt comparison removed. | presentation iterations registered; binaries pending upload |
| D11 | Record prior review observations with evidence class and limitations; missing raw run artifacts explicitly identified. | findings registry |
| D12 | Keep existing branch, model code, results, figures and data unchanged. Add dated registry and presentation iteration folder rather than restructure destructively. | repository change |

Latest slide index and checksums: presentation registry. No production simulation modifications or numerical reruns in this commit. Prior audit outputs are not included as original files because unavailable in current container. Future changes should link to D/E/F IDs, add evidence/run artifacts and update status, never overwrite historical findings.

## Subsequent update: LB01

- D13: Record executed literature benchmark and source pins; distinguish code/archived-output verification, approximate replay, conditional measurements and controlled simulations. See [LB01](LITERATURE_BENCHMARK_LB01.md).
- D14: Prioritize native chiller domain/flow calibration, WaterSplit WUE/COP input audit, and series/parallel hydraulic balances before claiming decision validity. 164/192 selected C3 hours flagged outside native domains.
- D15: Preserve fixed-command hard-cap cross-scoring separately from low price regret; retain source-specific architectures and explicit capacity scenario. No production model or historical result changed.
- D16: Register checksum-verified local executable package; upload of exact files pending. No new rerun in this documentation commit.

## LB02 / PROJ01 update

- D17: Add lexicographic feasible-plan projection and projected economic regret to evaluation methodology, without replacing original feasibility and regret. Explicit undefined-action/empty-set outcomes and normalized decision-space metric.
- D18: Register PROJ01 (30 baseline reproductions, 128 solves), LB02 (150 ordered day-pairs, 154 solves) and independent QZ8/9/10 + An85 conditional component checks; preserve raw outputs.
- D19: Keep mechanical-only common share interface separate from native full architectures; note no certified C3 domains or causal recourse. Register exact code, inputs, outputs, licenses and archive checksums. No production simulator, legacy numerical results or slides altered.

## LB03

D20 equipment conditional validation and actual temperature-domain maps; D21 native WaterSplit cooling/allocator and partial SOLhycool replay; D22 extend projection to workload decisions and count-only transitions; D23 preserve operational vs structural correction and causal recourse as separate proposed experiments; defer uncertain multiple evaluators. No changes to legacy simulator or slides. [Results](LB03_equipment_joint_repair/REPORT.md).

### LB03 follow-up

- Add actual-state domain audit, original-plan constraint decomposition, full joint and count-only event schedules, expanded report and exact core archive. Preserve first LB03 commit, historical model definitions and simulator. No new infrastructure designs or causal recourse executed. The core archive intentionally excludes the large RP1043 individual screened records and full pointwise WaterSplit verification output; reproducible using source inputs. SHA-256 `68f27604002bdb3c70e5cc68986a01fb0bf7329d075d63b167780b0f5d56c030`.

## LB04 — post-merge audit

- Add independent numerical regression test of LB03, strict cumulative-workload reoptimization, minimum-peak diagnostics and full-action temperature/PLR evidence screening. Retain all historical results and production simulator unchanged.
- Register LB-F24–LB-F26. New archive exact SHA-256 `767d8cb890af3639a0b9abc752754dd6d487061398fb8f2886b905b5a04ed444`, 12,626 bytes, ZIP CRC and Git blob verified. Contains exact script, output CSVs, solver log, report and checksums; relies on previously committed LB03 core archive, not third-party raw data. New results only numerical; no additional native experiment or physically validated map.
