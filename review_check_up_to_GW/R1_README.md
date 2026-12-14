# J-WAFS deck: R1 corrections (13 Dec 2026)

**File:** `JWAFS_modeling_R1_20261213.pptx`. It is a copy; the original `JWAFS_modeling_updated.pptx` is unchanged.

## What changed, in short

- **Fixed what was wrong.**
  - Slide 45 net withdrawal is now +0.8–1.4 m³ (was +0.8–1.5).
  - The slide 4 arrows now point the right way: Scheduler → IT, and makeup water into the tower.
  - WaterSplit m1 is flagged as not comparable.
  - W4 is added where it was missing (36/36 over cap).
  - Water-error wording now matches the data (up to 35%; W3 up to 12%).
  - Editorial leftovers ("supplied deck") are removed.
- **Said things more carefully.**
  - "Validation" becomes "numerical verification" wherever the evidence is a code check.
  - Historical runs are labelled as historical.
  - The P2 failures are explained by mismatched training endpoints, a counterfactual test, not by curve shape.
  - Average grid factors are labelled as not marginal.
- **Added three evidence slides** (main talk, slides 26, 28, 29):
  - **26:** simple baselines match or beat several of our models.
  - **28:** water-use metrics do not reveal groundwater exposure (Prineville wells vs planned air-cooled Vizag, whose source is unresolved).
  - **29:** groundwater dynamics are not yet identified, and which data would close the gap.
- **Updated the status, next steps, takeaways and evidence pins** (slides 27, 30, 31, 32).
- **Speaker notes:** a plain spoken script on every edited or new main slide.

Main talk: 32 slides plus a divider. The appendix (slides 34–83) is unchanged except for flagged corrections.

`CHANGELOG_R1_20261213.md` lists every edit with its before and after text and its evidence (claim IDs in `CLAIM_REGISTER_ADDENDUM.csv`).

## How it was checked

- **Every changed number was traced to a repository file or recomputed.** That includes the CB01 counts, R3/R7/R10 CSVs, a W-model grid test at 10/5/2%, the ESIF and GPU baselines, Meta rolling WAPE, the OCWD skill numbers and the Vizag stage arithmetic.
- **An independent reviewer fact-checked the deck.** All 3 must-fix and 6 should-fix items it found have been applied.
- **Text fit was checked with a font wider than Aptos.** No box is estimated to overflow.

**Corrections to my own earlier review:**
- Slide 71's "≤0.49%" was right for the 36 core combinations. Only 0.53% includes W4. It is restored, with the C1 own-controls result (8.6%) added.
- The "unseen hardware 8.5–9.7%" figure mixed in historical comparators. The clean holdouts are 6.5–8.8% when full-load power is known and 39–58% when it is not.

## Not done here, and still needed

1. **Render and look at it.** LibreOffice was not available on the cluster. Open the file in PowerPoint (or Keynote), check slides 4, 6, 19, 26–32 and 45 visually, and export the PDF.
2. **R2:** the 20-slide restructure, with quantitative figures, the colour/outline convention and the appendix consolidation.
3. **R3:** new results (full R3 sweep with an exact solver, P_FIX/CHWS fixes, PR #7 merged), only after reruns.

Rebuild from scratch with `r1_build/build_r1.py` (python-pptx). It reads only the original deck.
