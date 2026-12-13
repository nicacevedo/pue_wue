# Public facility validation — review release 2026-12-13

Additive evidence and acquisition protocol, not a newly calibrated facility model. Original scientific repository inspected: nicacevedo/data-center-externalities-modeling at 5a66d74646da10fc418ff063627ad9b24e0f514a. Target repository: nicacevedo/pue_wue, base b402fdaa8d8a8fc3171a13f74c09708f75338691. No frozen model, original proposal image, or private municipal meter record is included or modified.

## Contents
- source_registry.csv: 25 source entries; P0 is acquisition priority, not validation grade.
- esif_monthly_evidence.csv: 12 thermal summaries and approximate figure-digitized water targets.
- google_selected_2025.csv: nine selected secondary-accounting rows, not the full panel.
- reproduce.py and esif_summary.json: descriptive arithmetic only.
- SCIENTIFIC_REVIEW.md and VALIDATION_PROTOCOL.md: Markdown review and EV01–EV06 protocol. Figure captions replace local-only original images in the scientific review.
- status.json: preserve frozen validation gates.

## Provenance
ESIF thermal: https://github.com/M-D-Murphy/Data-Centre-Waste-Heat/tree/f2f733afb2e788a7a8ba1145f2f4d0762ecff133. Air blob 571d31f1845022e06751cbf8406295082654357e; liquid blob c93cbeb9a6ffc6fa2cbe50a49c3bac10ec4dd1c8. The air summary uses a misleading liquid header; raw schema and time coverage remain to be checked. Unweighted monthly means are not annual energy-weighted observations. Internal liquid capture does not imply dry external rejection.

ESIF water: Sickinger et al., NREL/TP-2C00-72196, Fig. 4, printed p. 6 (PDF index 12), https://docs.nlr.gov/docs/fy18osti/72196.pdf. Measured-water bars visually read to nearest 5 kgal, illustrative ±5 kgal band, not instrument error. No rescaling. 1,440 kgal = 5,450.993 m3 vs WUE-implied 5,443.2 m3; same-report arithmetic. Includes estimated sand-filter blowdown, excludes unmetered MAU humidification. Retain original STRUCTURAL_ACCOUNTING_ONLY and MONTHLY_SUPPORTED=false; diagnostic flag only. OEDI 8616 power/weather covers the period in principle; actual alignment pending.

Google secondary CSV: https://github.com/DumitruAndriuta/data-centre-water-energy/tree/cf21b32febfa56ef57f3e63a095909f59fe02d57, data/panel_water_merged_2022_2025.csv, blob be2e368989be93a7f6cda9972289343c8c49bee7. 128 location-years; 29 rows >=10 Mgal in 2025; min .1004497751, median .7707283555, max .9121901872. Primary report spot checks pending; no WUE, evaporation or groundwater share inference. Selected rows cannot independently reproduce cohort median.

AAU/RISE/Vanderbilt metadata inspected; raw acquisition and model tests pending. Other entries are prior inspected sources or leads.

## Reproduce
Run python reproduce.py in this directory. Optional --fetch-google or --google-csv PATH verifies the pinned Git blob and calculates the full cohort. Original default arithmetic ran locally; optional download branch not run. No independent predictive validation or new model fit is claimed.

## Review
Acquire, hash, verify and align raw sources, preregister whole campaign/site/time holdouts, compare common target and domain baselines, report uncertainty and component errors. No frozen status promotion until independent tests pass. The editable PPTX/PDF decks, report PDF exports and figures remain in the separate local review ZIP; they are not part of this text/data commit.

## Empirical follow-up — current status supersedes acquisition statements above

- [Gap closure ledger](GAP_CLOSURE_STATUS.md) and [derived-output verification](derived_output_checks.json).
- [Johra full counter audit](johra_counter_audit/README.md): 55,029 records, 381 complete hours; real chronological conditional test. Older instantaneous-flow assumption is not suitable for these cumulative counters.
- [Johra physical boundary](johra_physical_boundary/README.md): original CSV schematic inspected; supply/exhaust/RO feed meters separated; provisional units and sensor uncertainty retained. No direct transfer to DC cooling coefficients.
- [ESIF full thermal archive](esif_raw_thermal_audit/README.md): all 12 files processed, raw schema confirms air channel; thermal coverage 85.9%; monthly power support differs. Seasonal water proxy remains exploratory. No frozen water gate change.

New fits exist as diagnostics; the original release reports remain historical snapshots. No canonical simulation or validation status has been promoted. All new experiments are additive.
