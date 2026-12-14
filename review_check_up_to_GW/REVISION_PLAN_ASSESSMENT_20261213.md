# Assessment of the J-WAFS revision plan (Dec 13): checks, corrections, extensions

**Reviewed package:** `JWAFS_revision_review_20261213/`
- REVIEW_AND_REVISION_PLAN.md
- SLIDE_REVIEW.csv (80 rows)
- CLAIM_REGISTER.csv (C01–C25)
- SOURCE_REGISTER.csv (S01–S10)
- AGENT_IMPLEMENTATION.md

**Target deck:** `JWAFS_modeling_updated.{pptx,pdf,odp}`, 80 slides. Byte-identical to the Dec 10 master reassembled from `integrated_update/parts` (SHA-256 verified).

**Basis of this assessment:**
- Every quantitative claim in the plan was re-traced to repository files.
- The pue_wue robustness suite (R1–R10), R7 split-oracle reruns and CB01 were re-executed on clean checkouts earlier today (all reproduce, ≤5e-12; CB01 ≤0.02%).
- Findings come from the 11-pass project review (`~/review_runs/FULL_PROJECT_REVIEW_2026-12-13.md`).
- Labels: **V** = verified against files or by rerun; **R** = read only.

Companion files:
- `CLAIM_REGISTER_ADDENDUM.csv`: new and corrected claims C26–C40.
- `SLIDE_REVIEW_ADDENDUM.csv`: row-level corrections and additions to the slide ledger.

---

## 1. Verdict on the plan

**Adopt it as the scientific specification, with the corrections below.** It is accurate, well scoped and unusually careful about evidence classes, and it correctly reframes the talk around proposal progress. Every number I traced is right (§2).

Its weaknesses are of three kinds:

1. **Omissions that change conclusions.**
   - No naive baselines anywhere. Baselines overturn or weaken five "model" results the deck relies on.
   - The robustness oracle's own resolution is never mentioned.
   - Prineville's water physics is unidentified.
   - The project's most proposal-relevant demonstration (similar water metrics, very different groundwater exposure) is missing.
2. **A storyline still built around the facility model.** 25 main slides, of which 9 are formulation, would run 40–50 min and bury the findings.
3. **A delivery process too heavy to ship.** It requires registers, an equation register, an assumption registry and an ODP-master round trip before any slide changes. The ODP route is also not executable in this environment: there is no LibreOffice, while a PPTX toolchain already exists in the repo.

I recommend three releases (§8): **R1** corrections in place (fast, low risk), **R2** restructure, **R3** new evidence after reruns.

## 2. Verification of the plan's quantitative claims (all V unless noted)

| Plan claim | Check | Result |
|---|---|---|
| CB01 CPU grouped: Intel 8.757%, AMD 6.545%; family-only absolute 57.6/39.2% | CB01/README CB-F01 | ✓ |
| P2 violation hours 17/10/0/0 | CB-F03, ablation_summary.csv | ✓ (and reproduced) |
| 14/15 feasible; 10/11 approximate plans fail; 11/18 certified, 6 bounded, 1 infeasible | CB-F04; production_summary.csv | ✓ |
| CB-F06: 17.530528 vs 15.3488 m³, 9.671716 kW, 480 vs 298 ticks | CB01 README | ✓ (reproduced) |
| LB adapter 30·peak/1000 = 64.606 kW; Δfacility 35.125 kW | arithmetic | ✓ |
| CHWS 12 °C vs EIR limits 8.89/10 °C; dry min ambient 12.7 °C; C2 anchor 6.201 | cooling_sim.py:194–224, :205 | ✓ |
| PR #7 ESIF 459,161 / 451,448 / 6,073 h / 85.9% / 80.91% | PR #7 files | ✓ |
| Johra 55,029 rows, 381 h, 276/105, supply 13.17%, exhaust 63.92%, 9.27% | PR #7 files | ✓ |
| Meta 2025 73.43/50.45/26.40; persistence wins 3 of 4 rolling years | rolling_validation.csv | ✓ (2022/23/25 win; 2024 near-tie 0.339 vs 0.346) |
| Google prior-site 3.75/3.16/5.09%; fixed 80% "~9–10%" | google_metrics.csv | ✓ (9.05/9.61/9.74%) |
| Mudasarlova 246 + 61 = 307 m³/day; +3.526/0.310/0.344 pp | vizag_result.json, mandal recompute | ✓ |
| OCWD 3.59%/1.05%; AP 87,239 raw / 71,384 usable | GW1C report; AP status JSON | ✓ |
| Slide 45 net withdrawal +0.8261…+1.4483 → "+0.8–1.4" | arithmetic; basis = kWh per m³ on-site **consumption** saved (offsite_accounting.md:99) | ✓ The deck currently prints **+0.8–1.5**, which is wrong |
| Two-region 300 LPs, 1.82e-12; MAD 2 vs 51; psychrometric 21.85 vs 18.87 °C | critical audit | ✓ (reproduced) |
| PDF links: 7/8/10 on slides 76–78, none on 79–80, Sia unlinked | pymupdf | ✓ |

No numerical errors found in the plan.

## 3. Assessment of the ten P0 items

| ID | Verdict | Refinement / correction |
|---|---|---|
| **P0-01** P2/P3 shape vs endpoint | **Agree; extend** | Add the interpolation baseline. On SPECpower interior test points, straight-line interpolation between measured loads scores **0.89%** vs P3 1.60% (V), so "P3 best" is true only among fitted formulas. Report new-server P3 error 6.5–8.8% when full-load power is known and 39–58% when it is not (CB-F01 clean holdouts; the 6.5–8.8% (full-load power known; 39–58% if unknown) figures are historical comparators). Main-talk sentence: *"Power violations came from mis-set endpoints and scale, not from curve shape."* |
| **P0-02** WaterSplit m1 / W4 | **Agree; simplify** | The E = 2M/3 (CoC 3) sensitivity is correct, but it is still an unresolved denominator. Remove m1 from the main talk entirely; keep native replay plus the label "boundary not comparable" in the appendix. For W4 also state that its level is divided by K = 1.119, defined from Braun, so W4 is **not independent evidence about W0**. |
| **P0-03** Chiller domain / C2 anchor | **Agree; quantify** | Give magnitudes so the audience can judge materiality. Extrapolating to CHWS 12 °C raises COP by 6–8.5% (VSD) and 2.6–4.5% (air-cooled); clamping adds +6–8% chiller power, ΔPUE +0.008–0.010 at 1 MW IT. C2 anchor gives +1.7% COP. These are **small for PUE, decisive for feasibility** (only 1/10 days feasible when unsupported CHWS is rejected; integrated talk p20). |
| **P0-04** Hard-cap exactness | **Agree; add oracle resolution** | Missing: the historical reference optimum on the 10% split grid is itself above the 2% grid optimum by up to **2.13%** (15/75 scenarios >0.5%; reproduced). **Case-specific (revised after a direct check):** at the R3 conditions (NYC days, tower capacity 0.5, $0.06) the optimum moves −0.26% to −0.43%, which exceeds the W1–W4 price-regret differences (0.05–0.21%). However, R7 itself shows **no rank flips** between the combos it contains (P1 vs P2: 0/18 pairwise flips, max regret change 0.48 pp), because plans and oracle share the same grid error. **W-model test (run 2026-12-13):** re-solving P3-Wj-C3 on 10 two-plant days at 10/5/2% grids, the 10% run reproduces the published maxima exactly. Each plan's regret changes by ≤0.025 pp; maxima W1 0.204/0.180/0.216, W2 0.212/0.222/0.216, W3 0.053/0.048/0.044, W4 0.131/0.139/0.134%. **Correct wording:** *regret values are stable to ±0.03 pp under grid refinement; W3 < W4 < {W1, W2}; W1 vs W2 not distinguishable. The reference optimum itself is resolved only to ~0.3–2.1% (report as numerical-reference resolution).* My earlier "cannot be ranked" was too strong. |
| **P0-05** "Cross-validation" wording | **Agree** | Also slide 1's subtitle ("validation") and the HTML report title ("Integrated modeling and validation report"). Slide 18's reference "ground truth" (workshop deck) is the same problem. |
| **P0-06** ESIF / Johra | **Agree; correct two points** | (a) **ESIF HVAC failure needs its baseline.** A trivial last-30-day persistence scores daily WAPE **0.33** against the protocol model's 0.855 (V). The regime shift (12→~200 kW, 2024-03-29) lies *inside* the development period, so the failure was foreseeable model misspecification, not unpredictability. (b) **Johra:** the counter units are **documented**. The dataset PDF ("Description dataset.pdf") states Vw_1/2/3 cumulative volumes in [L] (Vw_1 whole system incl. reverse osmosis; Vw_2 supply-line humidifier; Vw_3 exhaust-line humidifier) and Flow_1/2 in [m3/h] (V, re-extracted). It also states the sensors were **not recalibrated since commissioning**. So the units are documented, but instrument accuracy, airflow and treatment boundary remain unresolved; keep those labels separate. Add the persistence baseline (previous hour beats the Vw_1 and Vw_3 regressions: 18.9% vs 22.5%; 47.1% vs 54.9%). The 13.17% supply result uses measured outlet states, i.e. reconstruction, not prediction. PR #7 must also fix its provenance commit (cites docs-only `5a66d74`) and its self-contradiction on raw ESIF availability before it is cited. |
| **P0-07** Water quantities | **Agree; one numeric fix confirmed** | Slide 45 currently prints **+0.8–1.5** → **+0.8–1.4**. Add: the withdrawal "increase" is driven by once-through river withdrawal (mostly returned) compared with potable on-site water. **Not commensurable without stress weighting**; say so on the slide. |
| **P0-08** Legacy matrices | **Agree; add W4** | Slide 44 omits W4, which breaks the cap in **36/36** returned plans. Slide 70 says "36 combinations" (39 incl. W4-C3). Slide 71: keep "≤0.49%" (correct for the 36 core combos over 10 days; 0.53% appears only when W4 is included) and add that C1 with its own controls costs up to 8.6% more (C33). |
| **P0-09** Proposal progress / planning | **Agree; rebalance** | See §4.3 and §5: lead with source-resolved exposure (novel, data-backed), then the groundwater data gate. Two-region erratum to appendix only. |
| **P0-10** Errata (Google units, duplicates, verifier) | **Agree** | Only relevant if Google/Microsoft numbers appear. Note the strict-replay PASS is reproducible only with the local evidence archive (withheld files), not from GitHub. Say so on the reproducibility slide. |

## 4. Issues the plan misses

### 4.1 Missing baselines (new P0-11; changes interpretation in five places)
The plan never asks for a naive comparator. Each of these is verified:

| Result as presented | Naive baseline | Consequence |
|---|---|---|
| W1–W3 "1.8% WAPE, R² 0.999" (slides 59, 68) | Ratio (median W/Q × Q) **11.8%** beats W1 (12.5%) and W2 (17.4%); seasonal naive **3.1%** vs W3 1.9% | The fit is emulation of the USGS *model*; gain over naive is ~1.3 pp |
| P3 1.60% (slides 6, 68) | Linear interpolation **0.89%** | "P3 best" only among formulas |
| ESIF HVAC 0.855 (planned M17) | 30-day persistence **0.33** | Failure is model structure, not inherent unpredictability |
| H100→B200 "transfer FAIL" 0.309 | TDP-scaled H100 model **0.173** (B200 in-sample 0.165) | "No transfer" becomes "transfer with a scale prior" |
| Johra Vw_1 22.5% / Vw_3 54.9% | Previous hour **18.9% / 47.1%** | Persistence wins |

Rule for every evidence slide: **show the best naive baseline in the same table, with the same cohort and metric.**

### 4.2 Prineville facility physics (P0 for any slide showing PRN water)
- The production default (`prineville_graybox.simulate`, model_version="canonical") is the legacy model, and the project's own architecture audit says `STRUCTURAL_ADEQUACY: FAIL` (V).
- In the structural model, **75–99% of conditioning water comes from humidifying to a 41.9 °F dew-point floor** recorded as design-spec, `as_operated: UNIDENTIFIED` (V). Relaxing it moves Q2-2012 water from 0.373 to ~0.006 L/kWh.
- **Any PRN/FC slide (planned M08) must state: "Prineville water is set by an unmeasured humidification setpoint; no PRN water coefficient is identified."**
- Never show PRN hourly or monthly water shapes from the legacy model.

### 4.3 The most novel result is absent
Recent work maps data-center water to sources, but the closest preprint ("Every Liter Has a ZIP Code", arXiv 2612.11647, Dec 2026) treats municipal supply as surface water. Prineville's municipal supply is groundwater (City water master plan: 28 wells, 100%). Status R: literature scan; confirm against the City WMCP before release, and do not show private meter data.

The Vizag case shows a different configuration:
- planned air-cooled chillers (environmental clearance and developer FAQ);
- the 246 m³/day fresh requirement is domestic, flushing, greenbelt and cleaning water, with no cooling water (repo `vizag_data_gap_closure/README.md:15`, V);
- the named supplier is Rural Water Supply & Sanitation. **The ultimate source is unresolved:** RWS&S schemes can draw groundwater or surface water. A Polavaram canal conveyance is reported as planned, not commissioned. **Do not describe Vizag's supply as surface water.**

Prineville's municipal supply is confirmed as groundwater (2023 Water System Master Plan: 28 production wells, valley-floor and airport-area aquifers). Facility withdrawals still cannot be assigned to individual wells, and incremental depletion is not quantified.

**The project's distinctive message** (a motivation and a demonstrated accounting distinction, not a claim that source-resolved accounting is new): *similar facility water metrics can correspond to very different groundwater exposures; cooling technology, supply origin, return pathways and aquifer response must be modeled separately.* This belongs in the main talk, ahead of the OCWD/AP data gate.

### 4.4 Groundwater evidence needs two caveats the plan omits
- **OCWD skill is fragile.** Removing 5 of 149 wells drops spatiotemporal skill from 1.05% to **0.25%**, and the median-well error worsens (V).
- **Holdout reuse.** GW-1B's frozen background was selected from GW-1C TEST results and GW-1B reuses the same TEST window (Nov 1997–Nov 1998) (V). B4–B6 will be scored on a contaminated holdout unless a new test window is declared now. State this in the data-gate slide.
- **Mechanism and data requirement, without overturning the verdict (synthetic, clearly labelled).**
  - The frozen V2 status stands: `LOCAL_RESPONSE_NOT_IDENTIFIED`, `NETWORK_SUPPORT_FINAL = NOT_EARNED`.
  - The failures are several, not one: every G1 cell fails `G1_intervention`, and G3 has a hard failure from false network edges under the null.
  - Errors-in-variables attenuation of OLS under multiplicative pumping-meter noise is **one** documented mechanism behind the local-response failure. With exact pumping, NIRE is 0.146 (below the 0.20 reference); IV recovers β within 3–14% at k ≤ 4 in a reviewer simulation. It does not explain the network false-edge failure.
  - Slide wording: *"Identification failed; one mechanism is pumping-meter error, which sets a minimum meter-accuracy requirement for the WRMS data request. Network support remains unearned."*

### 4.5 Mandal figures: what is safe
- Stage-of-extraction arithmetic is correct (81.95% → 85.47% Mudasarlova).
- The reported *net future availability* does not close with the GEC-2015 formula (41.46 vs 31.85 ham recomputed; Tarluvada +2.9, Rambilli +8.4) (V).
- **Show only stage (pp) bars, never "share of future availability",** until the transcription is checked.
- The Vizag diffusion-time numbers use confined storativity (4e-5–1e-3) instead of hard-rock specific yield (~0.01–0.03); do not show them.

### 4.6 Concrete slide defects not named in the plan
| Slide | Defect |
|---|---|
| 1 | Subtitle "validation" |
| 2 | Editorial leftover "Original deck cites CEEW 2026"; India groundwater figure unverified |
| 4 | Dashed arrow runs **IT equipment → Scheduler** (should be Scheduler → IT); water-source line merges into the tower-outlet line with no arrowhead; "Source: supplied deck" leftover (V, rendered) |
| 18, 30 | "supplied/original deck" phrasing |
| 19 | "2.2%" C2 regret is within oracle error; label pre-correction |
| 42 | Bullet glyphs inside table cells; overlapping footnote; stale "appendix 17" reference |
| 44 | W4 omitted (36/36 cap violations); mixed metrics on one axis |
| 70 | "36 combinations" (39 with W4) |
| 71 | "≤0.49%" is correct for the 36 core combos; add "C1 with its own controls: up to 8.6%" (correction 13 Dec: an earlier version of this table called 0.49% wrong) |
| Main talk | **0 figures in 29 slides**; only 1 slide with real speaker notes (13/80 deck-wide; README's "45 with notes" counts placeholders) |
| Appendix | Different template and legacy page labels (PDF p42 labelled "8", p70 "18") → broken cross-refs |

## 5. Storyline and structure: a tighter main talk

The plan's thesis is right but too long to say aloud. Proposed spoken thesis:

> *Whether a data center threatens community groundwater depends less on how detailed the facility model is than on getting power scale, equipment limits and hard caps right, and above all on where the water actually comes from. We have verified the facility side numerically and tested it against the few measurements available; the groundwater side is the open problem, and we now know which data close it.*

**Proposed main sequence:** 20 slides, ~28 min at 80–90 s per slide. Built from the plan's M01–M25, merged and reordered so findings come early and the proposal's A/B/C get real space.

| # | Title (insight-style) | Content (source) | Evidence class |
|---|---|---|---|
| 1 | Title + what changed since Dec 10 | pins both repos | — |
| 2 | India's data-center growth meets local water stress, but sources differ | verified CEEW/Systemiq, WRI-India, CGWB 2024 (AP 29.83%, 9/679 mandals); Vizag official estimates disagree 1–5 TMC; Google Aug 2026 air-cooling statement | Operator/official, dated |
| 3 | Our question and where we are on A/B/C | proposal thrusts with honest status bars | Proposed/status |
| 4 | One system, nested boundaries | redrawn slide 4 (IT → facility → source → aquifer; fixed arrows) | Diagram |
| 5 | Workload → IT power → heat | diagram with equations (from 31–34) | Model |
| 6 | Wet and dry heat rejection | merged 35/36 with equations, achieved vs commanded | Model |
| 7 | Water: evaporation ≠ makeup ≠ withdrawal ≠ depletion | slide 13/39 + grid attribution, units | Model |
| 8 | How we test models: same decisions, one reference, certified solves | slides 15/16/17 compressed; "numerical checks agree" | Numerical |
| 9 | Finding 1: power endpoints and scale, not curve shape, cause cap violations | CB-F01/F03 + interpolation baseline | Current numerical |
| 10 | Finding 2: equipment domain and control structure decide feasibility | chiller domain (1/10 days), Almería/SOLhycool conductance vs fixed approach | Catalog + measured component |
| 11 | Finding 3: water caps expose errors that prices hide | R3 cap failures (W1–W4 incl. W4 36/36) + CB01 certified; oracle-resolution caveat | Historical + current numerical |
| 12 | Finding 4: measured facility data: regimes break stationary models | ESIF 0.855 vs persistence 0.33; Johra boundary | Measured, conditional |
| 13 | Finding 5: for annual operator water, last year beats our models | Meta persistence 26.4% vs 50–73%; Google conditional prior fraction | Operator-reported |
| 14 | Saving on-site water costs electricity and moves water off-site | corrected slide 45 (+0.8–1.4), avg vs marginal, commensurability | Modeled accounting |
| 15 | Where the water comes from decides groundwater exposure | Prineville wells vs Vizag planned dry cooling + surface supply; θ-scenario stage bars | Static scenario + documentary |
| 16 | Groundwater dynamics: what's identified, what data close it | OCWD fragile skill; EIV/meter-noise requirement; WRMS/AP forcing gates; GW-1B holdout fix | Conditional hindcast + synthetic |
| 17 | Planning model next: corrected M0_new | energy balance (no slack), burden caps, response-matrix head constraint, regret over load scenarios | Proposed |
| 18 | Policy pathways we will test | coastal/desal, reuse, clustered vs dispersed; data gates | Proposed |
| 19 | Three takeaways and three next gates | one claim ID each | — |
| 20 | (backup) Reproducibility and limits | pins, what replays from GitHub vs local archive | — |

Changes relative to the plan:
- Plan M05–M10 (6 formulation slides) become main slides 5–8 (4). Full diagrams stay in the appendix, one zoom per branch.
- Plan M12/M17/M18 are reordered into numbered findings with baselines.
- Plan M20–M23 become slides 15–18 with the source-resolved result first.
- Plan M22 and M23 are kept short because they are *proposed*. Slide count should not imply delivered work.

**Three takeaways** (each traceable):
1. Facility models fail through **scale, limits and boundaries**, not missing curve detail (C04, C26, C10, C28).
2. **Against measurements, simple baselines often win** (Meta persistence, ESIF persistence, USGS ratio). Model complexity must earn its place (C16, C27, C28).
3. **Similar facility water metrics can mean very different groundwater exposure.** Cooling technology, supply origin, returns and aquifer response must be modeled separately. The groundwater network is the open problem: identification failed, and the failure defines the data request (C19, C36, C37, C20, C39).

## 6. Design and production corrections

- **Master format.** Use **PPTX** as the working master, not ODP. LibreOffice is unavailable here, and `python-pptx` is not installed, but the repo already contains a PPTX build toolchain (`build_v7.py`, `revise_findings.py`, `wording_final.py`, `omml.py` for editable equations). The ODP is 16 MB vs PPTX 3 MB with equal content. Export PDF from PowerPoint or LibreOffice on a workstation, and keep the ODP as an archived historical artifact.
- **Semantic colors.** The proposed blue inputs / red constants / purple fitted scheme is hard to separate under red–green colour-vision deficiency and on projectors. Add a redundant cue:
  - constants: thin outline;
  - fitted values: dashed outline or a small "fit" tag;
  - inputs: no outline.

  Check the palette with a colour-vision-deficiency simulator. Keep the legacy legend only on archived legacy slides; do not mix the two schemes on one slide.
- **Figures.** At least one figure per finding slide (9–16). Today the main talk has none. Generate figures from pinned CSVs; reuse the plan's §7 specification (it is good). Banner every legacy plot "historical run, Dec 2".
- **Text.** Main body ≥20 pt is right. Then dense slides (2, 18, 69, 78–80) must be split, not shrunk. Titles state the finding; footers carry evidence class + claim ID.
- **Speaker notes.** Every main slide gets a script (≈120–150 words), the exact claim IDs, and "if asked" caveats. This is where the qualifications go without cluttering slides.
- **Cross-references.** Renumber to M/A IDs and use visible page labels that match the PDF.

## 7. Plan items I would drop or defer
- Full equation register, assumption registry and 80/80 machine-checked slide map **before** any edit. Do these alongside R2; they should not block R1.
- An "updated HTML report" in the same release. Instead, retitle the existing HTML ("verification", not "validation") and add an erratum box. Rebuild only with R3.
- New mixed matrices or slides 70–72 regenerated from partial CB01 days. Agree with the plan: archive with banner until a full matched rerun exists.

## 8. Recommended execution

| Release | Scope | Effort | Gate |
|---|---|---|---|
| **R1, corrections in place** (on the existing 80-slide PPTX, new file) | Every wording fix and numeric fix (slides 1, 2, 4, 17, 18, 19, 44, 45, 70, 71, editorial leftovers); historical banners; baseline lines added to 19/42/68; slide 4 redrawn | ~1 day | Every changed number traced to a file (CLAIM_REGISTER + addendum) |
| **R2, restructured talk** | 20-slide main sequence (§5); merged diagrams; new finding slides 9–16 with figures and baselines; source-resolved slide 15; speaker notes; M/A numbering | 4–6 days | Render check of all slides; talk-only PDF is a literal subset; no "validated" |
| **R3, new evidence** | Only after reruns: full R3 sweep with exact hard-cap solver, P_FIX/CHWS/curve fixes, PR #7 fixed and merged, Prineville City-well attribution | research-dependent | Claims promoted from REVIEW_PENDING only with pinned outputs |

## 9. Decisions needed from you
1. **Audience and length** for the next talk: technical committee (~28 min, §5) or J-WAFS/funders (~15 min: slides 1–3, 9, 11–16, 19)?
2. **Prineville in the main talk:** may slide 15 name Prineville's city well supply from public documents (no meter data)?
3. **Open PRs:** may R2 cite PR #7 results as "review-pending", or wait until its provenance and status contradictions are fixed and it is merged?
4. **Master format:** confirm PPTX as the working master.
