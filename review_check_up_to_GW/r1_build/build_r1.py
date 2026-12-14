"""R1: corrections in place on a COPY of the Dec 10 80-slide J-WAFS master, plus 3 new evidence slides.
Usage: python build_r1.py orig.pptx out.pptx changelog.md
Every changed number is traceable to CLAIM_REGISTER(.csv / _ADDENDUM.csv) in review_check_up_to_GW/."""
import sys, re
from copy import deepcopy
from lxml import etree
from pptx import Presentation
from pptx.oxml.ns import qn

src, out, logf = sys.argv[1:4]
prs = Presentation(src)
S = list(prs.slides)                     # original order, 0-based
ORIG_IDS = list(prs.slides._sldIdLst)     # sldId elements in original order
log = []


def shp(i, name=None, contains=None):
    """Shape on ORIGINAL slide i (1-based) by exact name or unique substring of its text."""
    hits = [s for s in S[i - 1].shapes
            if (name is not None and s.name == name) or
               (contains is not None and s.has_text_frame and contains in s.text_frame.text)]
    assert len(hits) == 1, f"slide {i}: {name or contains!r} -> {len(hits)} hits"
    return hits[0]


def _fill(tf, text):
    body = tf._txBody
    ps = body.findall(qn("a:p"))
    pPr = ps[0].find(qn("a:pPr"))
    r0 = next((p.find(qn("a:r")) for p in ps if p.find(qn("a:r")) is not None), None)
    rPr = r0.find(qn("a:rPr")) if r0 is not None else None
    for p in ps:
        body.remove(p)
    for line in text.split("\n"):
        p = etree.SubElement(body, qn("a:p"))
        if pPr is not None:
            p.append(deepcopy(pPr))
        r = etree.SubElement(p, qn("a:r"))
        if rPr is not None:
            r.append(deepcopy(rPr))
        etree.SubElement(r, qn("a:t")).text = line


def set_text(i, name=None, text="", contains=None, why=""):
    s = shp(i, name, contains)
    old = s.text_frame.text
    _fill(s.text_frame, text)
    log.append((i, s.name or "(unnamed)", old, text, why))


def set_cell(i, tname, r, c, text, why=""):
    t = shp(i, tname).table
    old = t.cell(r, c).text
    _fill(t.cell(r, c).text_frame, text)
    log.append((i, f"{tname} r{r}c{c}", old, text, why))


def arrow_to_start(i, name, why):
    ln = shp(i, name)._element.spPr.find(qn("a:ln"))
    te = ln.find(qn("a:tailEnd"))
    he = etree.SubElement(ln, qn("a:headEnd"))
    for k, v in te.attrib.items():
        he.set(k, v)
    ln.remove(te)
    log.append((i, name, "arrowhead at end", "arrowhead at start", why))


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def clone(i):
    srcs = S[i - 1]
    new = prs.slides.add_slide(srcs.slide_layout)
    tree = new.shapes._spTree
    for el in list(tree):
        if el.tag not in (qn("p:nvGrpSpPr"), qn("p:grpSpPr")):
            tree.remove(el)
    for el in srcs.shapes._spTree:
        if el.tag not in (qn("p:nvGrpSpPr"), qn("p:grpSpPr"), qn("p:extLst")):
            tree.append(deepcopy(el))
    bg = srcs._element.cSld.find(qn("p:bg"))
    if bg is not None:
        new._element.cSld.insert(0, deepcopy(bg))
    return new


def nset(slide, name, text):
    hits = [s for s in slide.shapes if s.name == name]
    assert len(hits) == 1, name
    _fill(hits[0].text_frame, text)


# ------------------------------------------------------------------ new slides (cloned BEFORE editing their templates)
N1 = clone(23)   # baselines table (same 3-col, 5-row layout as slide 23)
N2 = clone(6)    # two-column: Prineville vs Vizag
N3 = clone(26)   # three-column: groundwater status

nset(N1, "Text 1", "EVIDENCE")
nset(N1, "Text 2", "Simple baselines match or beat several of our models")
nset(N1, "Text 3", "Same held-out data and WAPE for model and baseline; tasks differ (interpolation, transfer, persistence).")
nset(N1, "Text 8", "Held-out task")
nset(N1, "Text 10", "Our model vs simplest baseline")
nset(N1, "Text 12", "What it means")
rows = [("CPU power, interior loads", "P3 1.6% vs interpolation 0.9%", "New server, full-load power known: P3 6.5–8.8%"),
        ("Tower water vs USGS plants", "W1 12.5%, W2 17.4% vs ratio 11.8% (W3 1.8%)", "Targets are USGS model output: emulation, not validation"),
        ("ESIF HVAC, daily, test year", "Model 85.5% vs 30-day persistence 33%", "Regime shift lay inside the training period"),
        ("GPU H100 → B200 transfer", "Raw 30.9% vs rated-power scaled 17.3%", "Transfer needs a scale prior, not a new curve"),
        ("Meta, 18 campuses, 2025 withdrawal", "Site ratio 50.5%, pooled 73.4% vs last year 26.4%", "Persistence wins 3 of 4 years (actual electricity given)")]
cells = [("Text 14", "Text 16", "Text 18"), ("Text 20", "Text 22", "Text 24"), ("Text 26", "Text 28", "Text 30"),
         ("Text 32", "Text 34", "Text 36"), ("Text 38", "Text 40", "Text 42")]
for (a, b, c), (na, nb, nc) in zip(rows, cells):
    nset(N1, na, a); nset(N1, nb, b); nset(N1, nc, c)
nset(N1, "Text 44", "Not “simpler is better”: persistence can’t predict a response to new controls; but detail has not yet paid off in most rows.")
notes(N1, "This slide is new. For each model family we put the simplest sensible baseline next to our model, on the same held-out data and the same error metric. "
      "On interior CPU load points, straight-line interpolation between measured points beats our best curve; on unseen hardware P3 errs 8.5–9.7%. "
      "Our water regressions W1–W3 were fitted to USGS power-plant estimates that are themselves model output, so their low error is emulation; a one-parameter ratio beats W1 and W2. "
      "At NREL ESIF, last month’s HVAC power predicts the test year far better than the stationary model, because the regime changed during training. "
      "For GPUs, scaling by rated power removes most of the H100→B200 transfer error. For Meta campuses, last year’s withdrawal beats both coefficient models. "
      "If asked: these are different tasks; persistence is useless for control changes, which is why we keep the physics, but every result now shows its baseline. "
      "Sources: claims C26–C30, C16 (review_check_up_to_GW); recomputed in review on 13 Dec 2026.")

nset(N2, "Text 1", "WATER SOURCE")
nset(N2, "Text 2", "Water-use metrics do not reveal groundwater exposure")
nset(N2, "Text 3", "Public documents only; no facility demand is assigned to individual wells.")
nset(N2, "Text 9", "Prineville, Oregon (Meta campus)")
nset(N2, "Text 10", "City supply: 28 groundwater production wells, valley-floor and airport-area aquifers (City 2023 Water Master Plan).\n\n"
                    "Campus 2025 (operator report): 61 Mgal withdrawn, 38 Mgal consumed.\n\n"
                    "Not yet assignable to wells; head response not quantified.")
nset(N2, "Text 13", "Mudasarlova, Visakhapatnam (planned)")
nset(N2, "Text 14", "512 MW power requirement; air-cooled chillers (environmental clearance).\n\n"
                    "Design water: 246 m³/day fresh + 61 recycled for domestic, flushing, greenbelt and cleaning; no cooling water identified.\n\n"
                    "Supplier: Rural Water Supply & Sanitation; ultimate source unresolved.")
nset(N2, "Text 16", "Exposure = f(cooling, source share, returns, aquifer response), not WUE alone")
notes(N2, "This slide is new and connects the facility work to the proposal. Prineville’s municipal water comes from 28 groundwater wells, according to the City’s 2023 Water Master Plan; "
      "the campus withdrew 61 and consumed 38 million gallons in 2025. In Visakhapatnam, the Mudasarlova clearance plans air-cooled chillers; its 246 m³/day of fresh water is for domestic use, "
      "flushing, greenbelt and cleaning, and the named supplier does not tell us the ultimate source. A static screen: if all 246 m³/day were local groundwater, the host mandal’s stage of extraction "
      "would rise 3.5 points (81.95 → 85.47%); the true source share is unknown. Message: the same WUE can mean very different groundwater exposure, so source, returns and aquifer response must be modeled. "
      "If asked: we do not claim source-resolved accounting itself is new; we do not assign demand to specific wells. Claims C36, C37, C19, C40.")

nset(N3, "Text 1", "GROUNDWATER")
nset(N3, "Text 2", "Groundwater dynamics are not yet identified")
nset(N3, "Text 3", "Orange County (OCWD) public data and a synthetic known-truth study; no India dynamics yet.")
nset(N3, "Text 9", "Conditional hindcast")
nset(N3, "Text 10", "Weather adds 3.6% (time) and 1.1% (space-time) RMSE skill.\nFragile: 1.1% → 0.25% without 5 of 149 wells.\nGW-1B reused the test year: development evidence only.")
nset(N3, "Text 13", "Synthetic identification")
nset(N3, "Text 14", "Local response: not identified.\nNetwork support: not earned (false edges under a null).\nOne mechanism: pumping-meter error biases OLS estimates.")
nset(N3, "Text 17", "Data that close the gap")
nset(N3, "Text 18", "Metered pumping and recharge, with meter accuracy and on/off logs.\nA new, untouched test window.\nFacility source allocation and returns.")
nset(N3, "Text 20", "No calibrated aquifer network or dynamic India planning result yet; static screens only.")
notes(N3, "This slide is new. On Orange County data, adding realized weather to a season-and-trend baseline improves head prediction by 3.6% in time and 1.1% across space and time; "
      "that space-time gain falls to 0.25% if five of 149 wells are removed, so it is fragile, and these are hindcasts with observed weather, not forecasts. "
      "The follow-up GW-1B design reused the same test year, so it counts as development evidence. In the synthetic study with known truth, local response was not identified and network support was not earned; "
      "one documented mechanism is pumping-meter error, which biases ordinary least squares. That gives a concrete data request: metered pumping and recharge with known accuracy, a new test window, "
      "and facility source allocation. We present no dynamic India result. Claims C20, C38, C39.")

# ------------------------------------------------------------------ edits to existing slides (original numbering)
set_text(1, "Text 5", "Modeling electricity, cooling and water: framework, numerical verification and decisions", why="no field validation (P0-05)")
set_text(1, "Text 7", "10 Dec 2026, revised 13 Dec (R1)  •  Evidence: pue_wue b402fda; planning repo 394880b", why="evidence pins (S01–S09)")
set_text(2, "Text 14", "CEEW 2026; 4.5–6.5 GW projected for 2030", why="remove editorial leftover")
arrow_to_start(4, "Shape 41", "command flows Scheduler → IT (was reversed)")
arrow_to_start(4, "Shape 48", "makeup enters the tower basin (arrow pointed out of tower)")
set_text(4, "Text 5", "Conceptual topology (not P&ID): solid = physical flow; dashed = command or attributed grid water.", why="remove 'supplied deck'; legend")
set_text(6, "Text 3", "P1–P3 are baseline families; P4 is a candidate. Known-scale fits differ from unseen-hardware prediction.", why="CB-F01 (C02)")
set_text(6, "Text 10", "P1: affine in normalized load u\nP2: quadratic in u\nP3: piecewise linear/quadratic (kink at 0.1)\nP4: profiled activity + configuration (candidate)\n\n"
                       "Interior loads: interpolation 0.9% vs P3 1.6% WAPE. New server: P3 6.5–8.8% if full-load power is known; 39–58% if not (CB01).", why="baseline (C26, C02)")
set_text(7, "Text 18", "ESIF loop heat ≈81% liquid (12 monthly means; full-year raw 80.9%, PR #7 review-pending); not chip capture.", why="PR7 (C13)")
set_text(11, "Text 3", "C1→C3 also change controls; 12°C CHWS is outside the curves’ fitted range.", why="P0-03 (C41)")
set_text(13, "Text 10", "W0: Braun heat/mass-transfer numerical reference\nW1–W3: our regressions fitted to USGS modeled plant water (emulators)\n"
                        "W4: pilot-tower loss ÷ 1.119 (Braun-derived factor)\nCandidate: through-origin heat–weather", why="P0-02, P0-07 (C27, C06)")
set_text(13, "Text 16", "WUEᴱ = 1000 ΣE [m³] / ΣEᴵᵀ [kWh]: evaporation intensity, not withdrawal", why="label WUE_E (P0-07)")
set_text(15, "Text 18", "Exact on the represented grid; hard caps need a direct MILP or certified bounds (CB01: 11/18 certified, 6 bounded).", why="P0-04 (C10)")
set_text(16, "Text 32", "Evaluation", why="recomputation is not validation")
set_text(16, "Text 22", "1.2× peak heat; wet/dry installed shares; facility cap 2,550 kW; fixed site load 30 kW", why="baseline version (C42)")
set_text(17, "Text 2", "Numerical checks agree on the tested grids", why="not cross-validation (P0-05)")
set_text(18, "Text 24", "m1 is a makeup/WUE-type quantity per IT energy: not comparable", why="WaterSplit boundary (P0-02, C06)")
set_text(18, "Text 41", "7.03*", why="flag non-comparable")
set_text(18, "Text 49", "*Boundary not comparable. Different equations and boundaries — not an accuracy ranking; W0 is a numerical reference.", why="P0-02")
set_text(19, "Text 3", "Historical runs (pre-correction), numerical reference P3–W0–C3; not field failure rates.", why="P0-01/P0-08")
set_text(19, "Text 24", "Endpoint/scale mismatch at the dry limit (3 CB01 days: 17 → 0 h once endpoints match)", why="CB-F03 (C04)")
set_text(19, "Text 38", "2% grid: W regrets ±0.03 pp; P1/P2 ranks unchanged; P2 failures 51 → 55; reference optimum moves ≤2.1%.", why="grid test 13 Dec (C31)")
set_text(23, "Text 40", "79.6–83.0% liquid; full-year 80.9%†", why="PR7 (C13)")
set_text(23, "Text 42", "12 monthly means; †raw minutes, PR #7 review-pending; not chip capture", why="PR7 (C13)")
set_text(24, "Text 55", "*Dry-only: absent wet equipment guarded; original curves extrapolated. Dry is cheapest only because water is priced — not a technology ranking. "
                        "No CAPEX, redundancy or indirect water.", why="P0-07")
set_text(25, "Text 44", "Rise is mostly returned river water: weight by stress, use marginal factors.", why="commensurability (C34)")
# slide 26: current layered status (replaces stale Dec 10 gate count)
set_text(26, "Text 2", "What is verified, what is conditional, what is open", why="stale status (P0-05)")
set_text(26, "Text 3", "Status 13 Dec 2026 (b402fda; 394880b; branch 77ae721). No full-facility certification.")
set_text(26, "Text 1", "EVIDENCE STATUS", why="not a validation status")
set_text(26, "Text 9", "Numerically verified")
set_text(26, "Text 10", "DP = exhaustive oracle (1,000 cases)\nCB01 caps: 11/18 certified\nR1–R10 rerun on clean checkout (≤5×10⁻¹²)\nStrict replay 5/5; 300 LP checks", why="C01, C10, review reruns")
set_text(26, "Text 13", "Conditional evidence")
set_text(26, "Text 14", "Catalog chiller maps (temperature only)\nPilot coolers/towers: heat WAPE 7.8–12%\nESIF heat paths, Johra humidifier (PR #7, review-pending)", why="C07–C09, C13, C15")
set_text(26, "Text 17", "Open or failed")
set_text(26, "Text 18", "Full-facility water model\nPrineville humidification setpoint unidentified\nGroundwater identification failed (synthetic)\nPart-load, hydraulics, India data", why="C35, C39")
set_text(27, "Text 8", "Facility response, to validate", why="not yet validated")
set_text(27, "Text 21", "Obtain synchronized facility data (IT, flows, temperatures, electricity, makeup/blowdown) and metered pumping/recharge; predeclare tolerances; "
                        "build the corrected planning model (exact energy balance, burden caps, aquifer-response constraint).", why="P0-09 (C21)")
set_text(27, "Text 23", "Network and aquifer planning is not yet executed; static screens only.", why="P0-09")
set_text(28, "Text 2", "What we learned, and what remains open", why="takeaways traceable to evidence")
set_text(28, "Text 10", "P2 failures came from endpoints and scale, not curve shape; C1/C2 failures from equipment limits they omit.", why="C04, C41, C10")
set_text(28, "Text 15", "Against measurements, simple baselines often match or beat our models; complexity must earn its place.", why="C26–C30, C16")
set_text(28, "Text 20", "Water-use metrics alone do not determine groundwater exposure; source and aquifer response remain open.", why="C36, C37, C39")
set_text(29, "Text 3", "Pins: pue_wue b402fda; planning 394880b (+ branch 77ae721). PRs #4 and #7 review-pending.", why="evidence pins")
set_text(29, "Text 31", "github.com/nicacevedo/pue_wue (b402fda)  ·  github.com/nicacevedo/data-center-externalities-modeling (394880b)")
set_text(30, "Text 3", "The following pages preserve the December 2 technical appendix and selected detailed modeling / legacy result slides. They document the canonical model and earlier numerical comparisons, not adoption of the new candidate maps.", why="remove \"supplied\"")
set_text(30, "Text 4", "Historical 2 Dec material follows; R1 corrections are flagged in place. Current evidence: main sequence.")
# appendix
set_text(42, "TextBox 5", "Historical run. On 3 CB01 days, matching training endpoints removes P2 violations (17 → 0 h; counterfactual).", why="CB-F03 (C04); stale cross-ref")
set_text(42, "TextBox 21", "¹ Interior load points (interpolation 0.9%). New server: P3 6.5–8.8% if full-load power known; 39–58% if not.", why="C26, C02")
set_text(44, "TextBox 20", "No simpler water model reliably meets the cap; W4 breaks it in 36 of 36 plans.", why="W4 omitted (C32)")
set_text(44, "TextBox 2", "10 test days (5 synthetic, 5 NYC); P3 and C3 fixed. Caps at 60–90% of uncapped daily use; tariffs stay. 37 feasible cases (W1 found no plan once). "
                         "W4 (not plotted): 36/36 over cap. Errors vs the reference.", why="C32")
set_text(44, "TextBox 21", "Even W3, with daily errors up to 12%, breaks the cap in half of its plans. The plan uses the whole cap, so any error counts.", why="recomputed max 11.5% (R3 CSVs)")
notes(S[43], "Same story for water. When water only has a price, the simpler water models cost almost nothing extra, even with daily water errors up to 35%. When water has a daily cap, they break it in half or more of their plans, and W4 breaks it every time. Good enough for cost is not good enough for a limit. A daily facility cap is also not the same thing as a sustainable aquifer limit.")
set_cell(45, "Table 9", 2, 3, "+0.8–1.4 m³", why="arithmetic: −4/3 + 0.0366×(59…76) = 0.83…1.45 (C34)")
set_text(45, "TextBox 10", "Power plants: 59–76 kWh per m³ saved × NY averages (36.6 L/kWh withdrawn, 0.24 consumed); average, not marginal. "
                          "Withdrawn once-through water is mostly returned.", why="C34")
set_text(59, contains="W1–W3 calibrated to USGS estimates",
         text="W1–W3 fitted to USGS modeled plant water (emulators); W0: Braun numerical reference; W4: Almería loss ÷ 1.119 (Braun-derived).",
         why="C27, C06")
set_text(68, "TextBox 6", "*P4 uses measured activity. Baselines: CPU interpolation 0.89%; water ratio 11.8% (beats W1, W2), seasonal naive 3.1% (W3 better). USGS targets are modeled.",
         why="C26, C27")
set_text(70, "TextBox 1", "Appendix: 36 core model combinations (+3 W4–C3 = 39)", why="denominator")
notes(S[69], "Results for the 36 core combinations: failed plans and extra cost. The three W4–C3 combinations are not in this figure.")
set_cell(71, "Table 4", 2, 1, "Priced: regret ≤ 0.22% (grid-stable ±0.03 pp). Capped: W1–W4 break the cap in 51–100% of plans (W4 36/36).", why="C31, C32")
set_cell(71, "Table 4", 2, 2, "Margins chosen in-sample: none at 12.5% (W3), 20% (W2); W1 fails at 20%. Held-out (W2–W4): 33–34 of 37 succeed.", why="in-sample selection")
set_cell(71, "Table 4", 4, 1, "Tower-only: all 36 feasible; re-pick regret ≤ 0.49%; with its own controls C1 costs up to 8.6% more.", why="0.49% verified (36 core, 10 days); add kept-control result (C33)")
set_text(72, "TextBox 2", "Robustness test R8a; P3 and C3 fixed. Share of returned plans; cases with no plan excluded (3–6 per model at 20%). Margins selected in-sample.")
set_text(75, "TextBox 5", "• Hypothetical ~2 MW facility; hourly decisions\n• Tower-only and wet/dry plants\n• Synthetic days and 5 NYC weekdays (May 2024)\n• Deadlines (batch 12 h, training 20 of 24 h); all work done by midnight; power and cooling limits\n• 36 core combinations (+3 W4); P3–W0–C3 reference", why="denominator")
set_text(75, "TextBox 7", "• No full-facility validation; naive baselines often competitive\n• Representative curves; CHWS outside fitted range; assumed tariffs\n"
                          "• Optimal only over discrete choices\n• Average grid water factors, not marginal\n• India: static stage screen only; no groundwater dynamics identified\n"
                          "• Training uses one binary full-pool job, free pauses and a midnight cutoff; generalized model is not yet validated.", why="limitations update")

# ------------------------------------------------------------------ speaker notes for changed main slides
NOTES = {
 1: "Revised 13 December (R1): corrections only, same structure plus three new evidence slides. Evidence is pinned to both repositories. "
    "We use the word verification for numerical checks; nothing here is a full-facility field validation.",
 4: "One system: the scheduler commands IT work; IT power becomes heat; heat goes to a wet or dry branch; the wet branch draws makeup water from a source; purchased electricity carries attributed grid water. "
    "Dashed arrows are commands or attributed effects, solid arrows physical flows. The installed design is fixed; hourly heat allocation is a control.",
 6: "P1 to P3 are fitted curve families; P4 is a candidate that uses activity. Two different tasks: if a server’s measured full-load power is known, fitting its shape is easy, and straight-line interpolation "
    "between measured points is even better than P3 (0.89 vs 1.60%). Predicting an unseen server is much harder: P3 errs 8.5–9.7%. Node and facility boundaries must not double count host or CPU channels.",
 7: "Heat balance on one control volume. The legacy chilled-water path assumes all IT and conversion heat reaches the plant. At NREL ESIF, about 81% of loop heat goes to liquid in monthly means; "
    "the full-year raw audit (PR #7, review-pending) gives 80.9%. That is a pathway share at one site, not a chip-capture fraction.",
 11: "C1 to C3 add physical detail, but they also change topology and controls: C1 has no economizer. The legacy chiller curves are used at 12°C chilled water, above their fitted range (8.89 / 10°C); "
     "extrapolation raises COP 6–8.5%, which is small for PUE (about +0.01 when clamped) but decisive for feasibility. The C2 rating anchor gives 6.20 rather than the declared 6.1.",
 13: "Water terms are kept distinct: evaporation, makeup, blowdown, drift and leaks; steady-state makeup is COC/(COC−1) times evaporation. W0 is a Braun numerical reference. "
     "W1 to W3 are our regressions fitted to USGS power-plant water, which is itself model output, so they emulate a model. W4 rescales pilot-tower loss by a Braun-derived factor, so it is not independent of W0. "
     "Our WUE here is evaporation per IT kWh, not operator withdrawal.",
 15: "The DP and the MILP are exact over the represented discrete grid. With hard water caps, local pruning can miss the optimum, so capped problems use a direct MILP or certified bounds: "
     "in CB01, 11 of 18 capped solves are certified to 1e-7, six are bounded incumbents and one is proven infeasible.",
 17: "These are numerical checks, not cross-validation: the DP matches an exhaustive oracle on 1,000 cases, stored C3 objectives replay to 1e-12, and HiGHS certifies ten C1/C2 cases. "
     "They show the code solves the stated problem, not that the problem matches a real facility.",
 18: "Independent models disagree mainly because they measure different things. WaterSplit m1 is a makeup-type WUE per IT energy applied here to rejected heat, so its 7.03 is not comparable; "
     "we keep it only as a native replay. This is not an accuracy ranking, and W0 is itself a numerical reference.",
 19: "Historical runs, before the December corrections. P2’s violations were not caused by its quadratic shape: once training endpoints are matched, violation hours drop from 17 to 0 (CB01). "
     "We refined the reference split grid from 10% to 2%: regrets moved by at most 0.03 percentage points and no rankings flipped among P1/P2, although the reference optimum itself moves up to 2.1%.",
 23: "Measured components point to specific refinements: flow-dependent conductance for dry coolers, a quadratic fan law on the combined meter, and joint calibration of tower temperature and water loss. "
     "ESIF loop heat is now also covered by a full-year raw audit in PR #7, still under review.",
 24: "Same work, fixed design per case. Dry-only has the lowest operator cost only because water is priced in the objective; without CAPEX, redundancy and indirect water this is not a technology ranking.",
 25: "Raising the scarcity value cuts tower water by 45–61% in four climates at 59–76 kWh per m³ saved. With New York average factors, total consumption falls but withdrawal rises; "
     "that withdrawal is mostly once-through river water that is returned, so it is not commensurable with potable on-site water without stress weighting, and average factors are not marginal.",
 26: "Where we stand. Numerically verified: solvers, certified capped solves, clean-checkout reruns of all robustness experiments, strict replay of the empirical snapshots. "
     "Conditional: catalog chiller maps and pilot heat exchangers, plus ESIF and Johra audits still under review. Open or failed: a full-facility water model, Prineville’s humidification setpoint, "
     "groundwater identification, part-load and hydraulics, and India data.",
 27: "Next steps: synchronized facility data and metered pumping and recharge, predeclared tolerances, and a corrected planning model with an exact energy balance, absolute burden caps "
     "and an aquifer-response constraint. Network planning is not executed yet.",
 28: "Three takeaways, each tied to evidence. First, feasibility failures came from power scale, equipment limits and hard caps. Second, simple baselines often match or beat our models on measured data. "
     "Third, similar water metrics can mean very different groundwater exposure, and that is the open problem we are now tackling.",
 29: "Everything is pinned to commits in both repositories; open pull requests #4 and #7 are marked review-pending. The robustness experiments were rerun from clean checkouts on 13 December.",
}
for i, t in NOTES.items():
    notes(S[i - 1], t)

# ------------------------------------------------------------------ plain-language notes (override) + leftovers
sys.path.insert(0, "/home/nacevedo/review_runs/r1")
from notes_r1 import NOTES2
for k, t in NOTES2.items():
    notes({"N1": N1, "N2": N2, "N3": N3}[k] if isinstance(k, str) else S[k - 1], t)
set_text(18, "Text 5", "Source: integrated literature benchmark, archived 8e09b86; see HTML Appendix A.", why="remove 'supplied'")

# ------------------------------------------------------------------ order: insert N1 after 25, N2 and N3 after (old) 26
ids = prs.slides._sldIdLst
n1, n2, n3 = list(ids)[-3:]
for e in (n1, n2, n3):
    ids.remove(e)
e26, e27 = ORIG_IDS[25], ORIG_IDS[26]
ids.insert(list(ids).index(e26), n1)      # N1 before old 26
k = list(ids).index(e27)
ids.insert(k, n3); ids.insert(k, n2)      # N2, N3 before old 27

# ------------------------------------------------------------------ footer stamp + page numbers for main sequence and divider
for k, sl in enumerate(prs.slides, 1):
    for sh in sl.shapes:
        if not sh.has_text_frame:
            continue
        for p in sh.text_frame.paragraphs:
            for r in p.runs:
                if "Research update • 10 Dec 2026" in r.text and "rev." not in r.text:
                    r.text = r.text.replace("Research update • 10 Dec 2026", "Research update • 10 Dec 2026, rev. 13 Dec (R1)")
        if k <= 33 and sh.left > 11.5 * 914400 and sh.top > 6.9 * 914400 and re.fullmatch(r"\d\d", sh.text_frame.text.strip() or "x"):
            sh.text_frame.paragraphs[0].runs[0].text = f"{k:02d}"

prs.save(out)
with open(logf, "w") as f:
    f.write("# R1 change log (slide numbers = ORIGINAL 80-slide numbering)\n\n")
    f.write("New slides: N1 'Simple baselines…' (inserted after 25), N2 'Similar water metrics…' and N3 'Groundwater dynamics…' (after 26). "
            "Main sequence is now 32 slides + divider; appendix unchanged in order. Footers stamped 'rev. 13 Dec (R1)'; page numbers 1–33 renumbered. "
            f"Speaker notes written for {len(NOTES)} edited main slides and all 3 new slides.\n\n| Slide | Shape | Before | After | Why / claim |\n|---|---|---|---|---|\n")
    for i, n, a, b, w in log:
        clean = lambda x: x.replace("\n", " ⏎ ").replace("|", "\\|")
        f.write(f"| {i} | {n} | {clean(a)} | {clean(b)} | {w} |\n")
print("edits", len(log), "slides", len(prs.slides))
