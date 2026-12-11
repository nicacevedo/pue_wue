# J-WAFS integrated modeling and evidence update — December 10, 2026

Research evidence baseline: [`b09766b8ed787af6501ab84853d354bced018d94`](https://github.com/nicacevedo/pue_wue/commit/b09766b8ed787af6501ab84853d354bced018d94). Presentation and report are updated documents, not changes to the canonical solver, physical equations in the simulator, or measured data.

## Documents

| Artifact | Content | Repository storage |
|---|---|---|
| [Presentation-only PDF](JWAFS_presentation_only.pdf) | 29 main slides | Direct file |
| [Integrated HTML report](JWAFS_integrated_results_updated.html) | Comprehensive findings, 22 gates, 23 tables, original 11 literature figures retained | Direct file |
| Complete PDF | 80 slides: 29 main, 1 divider, 50 legacy technical slides | 6 exact binary parts |
| Complete PowerPoint (PPTX) | 80 slides; editable main and preserved appendix | 4 exact binary parts |
| Complete Impress (ODP) | 80-slide master | 19 exact binary parts |
| [Main sequence + appendix divider PPTX](source_snapshot/main.pptx) | 30 slides, editable intermediate | Direct file |

The connector rejected larger single-blob transfers; the three larger originals are stored in `parts/` as contiguous raw binary byte ranges, **not** as changed or compressed presentations. Each part's Git SHA-1 matches the local original; the complete SHA-256, byte counts and Git object IDs are in [manifest.json](manifest.json). In a repository checkout, from this directory run:

```sh
python reassemble.py
```

The script writes all five original artifacts to `assembled/`, verifies every part and each complete artifact (SHA-256 and Git blob identity), and refuses to overwrite different files. It was tested locally on equivalent exact-byte parts with all five outputs byte-identical to the source files. Remote tree validation checks the committed component Git object IDs. The larger files are not directly viewable as single files in GitHub until reassembled; the compact PDF and HTML are direct files. Use raw download of the HTML to open it in a browser. The `source_snapshot/` retains historical builder/merge/report scripts and intermediate PPTX; builders use local input paths and are not a standalone portable build pipeline. Original presentation versions and earlier pending-upload manifests are preserved.

## Evidence and interpretation

- Canonical DP recurrence: 1,000 exhaustive-oracle cases, zero disagreements. HiGHS independently certified ten tested C1/C2 discrete objectives; Gurobi unavailable, no performance claim. Full mode reduction valid only for tested additive independent-hour objectives; water caps require retention of relevant alternative modes.
- 300 stored C3 day objectives reproduced. This is numerical verification of represented models, not field validation or full plotting entrypoint verification. Same-boundary wet/dry/hybrid and absent-tower candidate guard retained as separate experiments.
- G03/G05: 167 catalog full-load pairs, 40 native daily runs including 30/30 feasible candidate days within selected temperature domains, lowest selected dry mechanical ambient 7.5 C. Exact equipment revision, 105/109 kW TICA rating, per-unit hydraulics, native PLR, electrical configuration and field/winter validation remain open. No canonical replacement.
- SOLhycool conditional measured pilot: dry cooler 7.85% WAPE, combined fan quadratic 8.07%, heat closure 3.30%; site-specific, not universal. W0 temperature/water joint calibration remains unresolved. GPU board-to-meter candidate and group holdouts are conditional on telemetry and meter provenance.
- Direct and upstream operational water remain distinct; withdrawal, consumption, makeup and return are not interchangeable. Average attributed grid water is not marginal dispatch. India groundwater network planning remains a research extension, not implemented or validated here.

## Research traceability

[Master independent audit](https://github.com/nicacevedo/pue_wue/tree/b09766b8ed787af6501ab84853d354bced018d94/independent_reference_audit) links all completed campaigns, their executable tests, exact results, and sources. [Current gate matrix](https://github.com/nicacevedo/pue_wue/blob/b09766b8ed787af6501ab84853d354bced018d94/independent_reference_audit/chiller_gate4/gate_matrix.tsv) records six scoped green, two conditional catalog-domain passes, and fourteen remaining partial/improved gates. No new experiments are claimed in this documentation release. No canonical code or prior results overwritten.
