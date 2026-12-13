# Research registry — 2026-12-10

This dated supplement records the December literature, validation and presentation iterations. It is not a change to the implemented simulator or a claim that the generalized model has been validated. Baseline: `8e09b86d853156bd6860798d9aaa3edec2921a1b` (slides-findings-revision); main at `06db4eb76c6a4a8a0727c395a1235552ed5844e7`. Preserve all historical model identifiers, scripts, data, figures and results.

## Index
- [Model specification and corrections](MODEL_SPECIFICATION.md): general intended system and legacy special case.
- [Findings and evidence](FINDINGS.md): numerical observations, limitations, and evidence status.
- [Model register](MODEL_REGISTER.md): existing numbered models and proposed extensions versus independent references.
- [Validation roadmap](VALIDATION_ROADMAP.md): experiments, acceptance gates, prioritized tasks.
- [Source register](SOURCES.md): primary references, datasets, acquisition links and roles.
- [Change register](CHANGELOG.md): decisions, rationale and status.
- [Presentation registry](../../../../JWAFS_presentation/iterations/2026-12-10/README.md): iterations, slide mapping, binary SHA-256 manifest and upload status.

Use evidence classes: measured-data fit/test; conditional prediction; numerical verification/reproduction; catalog-curve calculation; assumed sensitivity scenario; proposed model. Do not equate reference-model predictions with measured truth. Results recorded from earlier December review sessions are marked as reported where raw artifacts are not present; re-run and retain executable provenance before citing in a paper.

No raw third-party archives redistributed. No numerical results or existing slides overwritten. The enriched original presentation is the intended master; the standalone framework is an alternate explanatory deck, not a replacement. The binary files are registered but not yet present in this commit; see presentation manifest and upload instructions.

## LB01 — integrated literature comparison (subsequent update)

See [LITERATURE_BENCHMARK_LB01.md](LITERATURE_BENCHMARK_LB01.md) for new executed model replays, measured topology checks, common-price and cap tests, explicit domain limitations, missing inputs, and the local artifact checksum. This is a separate evidence record from prior F01–F20; the full local executable bundle still needs upload.

## LB02 — recoverability and literature cross-evaluation

[Report and reproducibility bundle](LB02_recoverability/LB02/REPORT.md) · [Archive layout and SHA-256](LB02_recoverability/ARCHIVE_NOTE.md). Includes PROJ01 and LB02 raw results, exact inputs, scripts, solver logs, independent water closures, and a directed cross-evaluator matrix. Projection is a standard proposed evaluation dimension; older historical runs have not all been retrofitted.

## LB03 — equipment evidence and joint repair

[Report](LB03_equipment_joint_repair/REPORT.md) · [Archive status](LB03_equipment_joint_repair/ARCHIVE_NOTE.md). RP1043 grouped tests, warm-temperature maps, exact WaterSplit native module replay, SOLhycool component replay, three-day workload–power–cooling–water projection and count-only switching. Native full scheduling/plant reproduction and warm-flow/capacity validation remain incomplete.

### LB03 expanded reproducibility record

[Expanded LB03 report](LB03_equipment_joint_repair/REPORT_EXPANDED.md) and [verified core bundle](LB03_equipment_joint_repair/LB03_core_repository.zip) supplement the first LB03 commit. Full hourly joint and equipment event outputs, per-branch temperature/PLR domain audit, source-plan cross-scoring and exact source hashes are now committed. The previous report remains historical, including its original WaterSplit allocation check. No production changes.

## Independent review (2026-12-12)

[Review response and controlled correction tests](../2026-12-12/README.md). The fixed-load scaling discrepancy, coefficient-wise median power endpoints, and WaterSplit-m1 accounting boundary confound previous headline comparisons. LB01–LB04 remain historical numerical benchmarks; do not use their affected headline rates as production-aligned/physically validated findings. See dated response for confirmed versus pending issues, actual sensitivity results, and correction priorities. The reviewer’s original full report is pending archival on their work branch.
