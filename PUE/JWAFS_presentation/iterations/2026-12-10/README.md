# December 2026 presentation iterations

Intended master: **JWAFS_enriched.odp / JWAFS_enriched.pdf** (65 visible slides). Preserve prior versions, not just newest. These exact files were verified locally on 2026-12-10. The attached original master matched JWAFS_revised.pdf byte-for-byte. No existing results recalculated.

| Iteration | Visible slides | Purpose |
|---|---:|---|
| JWAFS_revised | 47 | Original enriched technical deck; legacy simulator and results |
| JWAFS_model_framework | 42 | Standalone intended physical model, alternate explanatory version |
| JWAFS_enriched | 65 | Original 47-slide master plus 18 new slides; targeted refinements; original findings and figures preserved |

## Enriched slide map

1–9 motivation and research gap; 10 workload/progress; 11 IT power diagram; 12 binary execution vs GPU intensity; 13 heat capture/transport; 14 wet plant feedback; 15 dry plant; 16 achievable controls; 17 C1–C3 and facility accounting; 18 direct water; 19 indirect grid water/emissions; 20 general optimization; 21 legacy operating problem; 22 sensitivity; 23–24 reference feasibility; 25–28 historical results; 29 planning; 30 questions; 31 notation; 32–33 physical circuits/economizers; 34–37 power, useful work, device boundary and derivatives; 38–43 thermal/hydraulics, alternatives, tower feedback, chiller EIR/staging/Gordon–Ng; 44–47 water families, independent comparators, candidate refinements, Braun; 48 grid-water; 49–52 legacy constraints, restart/horizon, facility and networks; 53–60 benchmark results, independent validation, original 36 combinations and limitations; 61–65 references.

General equations and proposed controls are not implemented merely because presented. Historical simulations retain 24-hour deadline, one binary training pool, free pauses, representative equipment and numerical reference.

## Binary upload status

**Pending:** the connector can write text/Git objects but cannot access local binary bytes for upload; direct git network unavailable. No PDF/ODP binary is claimed present here. See [manifest](manifest.csv) for exact checksums, Git blob IDs and sizes. The companion local upload archive places the files in this directory; extract into a checkout on the research branch, verify SHA-256, stage only these six files, commit and push. Update manifest status after verifying remote tree. Keep original binaries intact. Builder scripts may be retained separately as historical source snapshots, but depend on local input paths and are not a portable build pipeline.

[Research registry](../../../SPECpower_full_suite_bundle/my_docs_md/ResearchRegistry/2026-12-10/README.md)

## Later integrated research update

See [integrated_update](integrated_update/README.md) for the latest 29-slide talk and 80-slide master, HTML report, and exact-byte multipart storage. This later version does not change the pending status of the six older binaries listed above.
