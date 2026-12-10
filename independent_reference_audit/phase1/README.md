# Independent reference audit — 2026-12-10

Repository access failed. No repository content, experiments or files were inspected or changed. These files are independent reference calculations, not validation of the repository. Literature entries are individually identified with level of review; most were assessed at abstract, excerpt or landing-page level and full-text/primary raw-data retrieval remains outstanding. Four SPEC benchmark curves were transcribed and evaluated. All other calculations use published coefficients or explicitly illustrative assumptions. No exhaustive systematic review is claimed. No equipment parameter in the illustrative scenario should be treated as a fleet-wide estimate.

- `source_register.tsv`: 75 unique reference entries (includes separate data, paper and benchmark entries). Tab-delimited, UTF-8. Status indicates what was actually inspected. Repository bibliography overlap unknown.
- `reference_checks.py`: pure Python 3 reproducible calculations. No dependencies.
- `results.json`: actual output of the script. Run `python reference_checks.py` to regenerate.
- `audit_checklist.md`: proposed implementation and experimental gates.

A01: held-out target-load points on four individual SPECpower benchmark curves; selected endpoints (and midpoint for the second model) are calibration points, excluded from both error estimates. This is interpolation validation, not independent workload or server generalization.
A02: heat and water balance on illustrative water-cooled chiller topology.
A03: grid-water factor using the published Gupta et al. 2024 coefficients, with hypothetical generation mixes.
A04: evaluation of published direct water regressions at selected temperatures. Conservative script bounds are chosen by the auditor, not a claimed published validity certification.
A05: synthetic wet-vs-dry total-water crossover.
A06: synthetic two-hour scheduling tradeoff.
A07: ratio aggregation identity.
