"""Build JWAFS_draft_v3.pptx from the reviewer's deck (revised_docs/JWAFS_reviewed_draft.pptx).
Changes: verified numbers and sources (Nov 27 outputs), slide 8 mechanism figure, corrected response-curve figure,
new backup slide on water-cap safety margins. Run after figs/make_figs.py:  python build_v3.py"""
import copy
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
p = Presentation(HERE / "revised_docs/JWAFS_reviewed_draft.pptx")
S = {i + 1: s for i, s in enumerate(p.slides)}


def shp(sl, sid):
    return next(sh for sh in sl.shapes if sh.shape_id == sid)


def text(sl, sid, *lines, size=None):
    tf = shp(sl, sid).text_frame
    paras = list(tf.paragraphs)
    while len(paras) < len(lines):
        paras[-1]._p.addnext(copy.deepcopy(paras[-1]._p)); paras = list(tf.paragraphs)
    for extra in paras[len(lines):]: extra._p.getparent().remove(extra._p)
    for para, t in zip(tf.paragraphs, lines):
        for r in para.runs[1:]: r._r.getparent().remove(r._r)
        (para.runs[0] if para.runs else para.add_run()).text = t
        if size: para.runs[0].font.size = Pt(size)


def notes_ref(sl, ref, spoken=None):
    """Keep the reviewer's spoken script (or replace it); replace the 'REFERENCE / Q&A ONLY' part."""
    old = sl.notes_slide.notes_text_frame.text
    head, sep, _ = old.partition("REFERENCE / Q&A ONLY (not spoken):")
    if spoken is not None:
        first = head.split("\n")[0]
        head = f"{first}\n{spoken}\n\n"
    sl.notes_slide.notes_text_frame.text = (head if sep else old + "\n\n") + "REFERENCE / Q&A ONLY (not spoken):\n" + ref


def picture(sl, sid, path):
    pic = shp(sl, sid)
    old = pic._element.blipFill.blip.rEmbed
    _, rId = pic.part.get_or_add_image_part(str(path))
    pic._element.blipFill.blip.rEmbed = rId
    if old != rId: pic.part.drop_rel(old)
    return pic


def fit(pic, path, width_in, left_in, top_in):
    from PIL import Image
    w, h = Image.open(path).size
    pic.left, pic.top, pic.width, pic.height = Inches(left_in), Inches(top_in), Inches(width_in), Inches(width_in * h / w)


SIM = "Simulated: hypothetical ~2 MW site; reference model, not measurements."

# ---- 8. power result: compact table left, mechanism figure right ----
s = S[8]
cols = {0: (0.65, 2.55), 1: (3.30, 1.40), 2: (4.80, 1.80)}
for row in ((5, 6, 7), (8, 9, 10), (12, 13, 14), (15, 16, 17)):
    for c, sid in enumerate(row):
        sh = shp(s, sid); sh.left, sh.width = Inches(cols[c][0]), Inches(cols[c][1])
text(s, 5, "IT power model", size=16); text(s, 6, "CPU error", size=16); text(s, 7, "Plans breaking limits", size=16)
for sid in (5, 6, 7): shp(s, sid).top = Inches(1.40)
for sid in (8, 12, 15): shp(s, sid).text_frame.paragraphs[0].runs[0].font.size = Pt(20)
hl = shp(s, 11); hl.width = Inches(6.05)
pic = s.shapes.add_picture(str(HERE / "figs/p2_headroom.png"), Inches(6.75), Inches(1.25), width=Inches(6.05))
text(s, 18, "P2 is ~1% low (6.6–7.4 kW) exactly where its plan left ≤ 1.5 kW of slack.")
text(s, 3, "Nov 27 NYC sweep (Sim_figs/test/sweep_by_combo.csv): W0, C3 fixed; 75 scenario-days; P2 had no no-plan cases. "
           "Example: May 15, 75% wet capacity.")
notes_ref(s, "45 s. With W0 and C3 fixed, P2 breaks a reference limit in 51 of 75 NYC scenario-days; P1 and P3 in none, and none of the three "
             "fails to find a plan. (P3 with the simpler C2 breaks limits 14–15 times: the comparison holds the other layers fixed.) "
             "Figure: one P2 plan (May 15, 75% wet capacity, $0.06/kWh adder). The optimizer fills the dry plant to ~100% of capacity; P2 "
             "under-predicts that load by 6.6–7.4 kW while its slack is 0.03–1.5 kW, so the same plan is over capacity in 12 of 24 hours. "
             "Source: analysis_plots/p2_feasibility_hourly.csv. A 2% planning margin removes all P2 failures (Robustness R8b).")

# ---- 9. water result ----
s = S[9]
text(s, 5, "Water priced, no cap: cost regret ≤ 0.16% (same models, 75 NYC days).")
text(s, 6, "With a daily cap on on-site water use: share of plans that break it (reference check)")
text(s, 17, "10 days × 4 caps (60–90% of uncapped use): 37 cases with a feasible reference plan; W1 found no plan once.")
text(s, 3, "Robustness R3 (R3_budget_*.csv); P3, C3 fixed; cap on daily on-site consumption (a withdrawal cap is equivalent: withdrawal = 4/3 × consumption).")
notes_ref(s, "50 s. Priced: with P3 and C3 fixed, W1–W3 cost at most 0.16% more than the reference (kept controls, 75 NYC scenario-days). "
             "Capped: daily cap on on-site water consumption at 90/80/70/60% of the reference's uncapped use, 10 days (5 synthetic, 5 NYC). "
             "The cold day allows only the 90% cap, so 37 of 40 cases have a feasible reference plan. Plans breaking the cap: W1 20 of 36 "
             "(56%, worst +53%; no plan once), W2 26 of 37 (70%, +20%), W3 19 of 37 (51%, +12%); W4 (measured pilot tower, outside the 36) "
             "36 of 36. Plans within the cap cost ≤ 0.27% more. Why: cost compares plans, so a level bias cancels; a cap needs the level right, "
             "and the optimizer spends the cap to the last liter. A daily facility cap is a first stand-in for a groundwater limit, not an "
             "aquifer model. A planning margin fixes it (backup): 12.5% for W3, 20% for W2, more than 20% for W1.",
          spoken="The water experiments show a related effect. When water is only priced, the simpler water models cost almost nothing extra. "
                 "When we add a daily cap on on-site water use, the same models break the cap in half or more of their plans. "
                 "A model that is good enough for cost may not be good enough for a binding limit. "
                 "Groundwater permits are such limits, which is why reliable facility water models matter for the groundwater project.")

# ---- 10. trade-off ----
s = S[10]
text(s, 3, "Two-plant, 4 synthetic days (cold day unchanged), jobs fixed, water value $0 → $50/m³ (Sim_figs/cooling_sim_frontier.csv). " + SIM)
notes_ref(s, "45 s. Reference P3–W0–C3, two-plant, jobs fixed. Water value $0 → $50/m³: tower water −61% hot-dry, −60% hot-humid, −57% "
             "shoulder, −45% mild; extra electricity 75, 72, 59, 76 kWh per m³ saved; cold day unchanged (already at minimum tower water). "
             "Counting power-plant water with NY grid average factors (36.6 L/kWh withdrawn, 0.24 L/kWh consumed), drier cooling lowers total "
             "consumption and raises total withdrawal in every tested case (Summary §4.7). Average, not marginal, factors. Curves in backup.")

# ---- 14. combinations ----
s = S[14]
text(s, 3, "Nov 27 NYC sweep (Sim_figs/test/sweep_by_combo.csv). Failed plans = reference violations + no plan; kept-controls regret, feasible plans only.")
s.notes_slide.notes_text_frame.text = ("75 scenario-days: five NYC weekdays × five price adders × three wet capacity shares. C1 labels a+b = reference "
    "violations + no plan; C2/C3 have no no-plan cases. Kept-controls regret on feasible plans only; P2's small regret covers only its few "
    "feasible plans. Within a cooling column, the water model moves failures by ≤ 2 and regret by ≤ 0.5 points.")

# ---- 15. conclusions table ----
s = S[15]
tbl = shp(s, 5).table
for (r, c), t in {(2, 1): "Priced: regret ≤ 0.16%. Capped: W1–W3 break the cap in 51–70% of plans.",
                  (2, 2): "Margins: W3 needs 12.5%, W2 20%, W1 > 20%.",
                  (4, 1): "Tower-only: all 36 combinations feasible; max re-pick regret 0.49%."}.items():
    tf = tbl.cell(r, c).text_frame
    for extra in tf.paragraphs[1:]: extra._p.getparent().remove(extra._p)
    for run in tf.paragraphs[0].runs[1:]: run._r.getparent().remove(run._r)
    tf.paragraphs[0].runs[0].text = t
s.notes_slide.notes_text_frame.text = ("Literature questions can be retested across model structures; not yet done. C1/C2 cannot show some free-cooling "
    "reversals. Tower-only (Sim_figs/tower_only/by_combo_10days.csv, 36 combinations, 10 days): no plan breaks a limit; max re-pick regret 0.49% "
    "(P1–W0–C2); kept-controls max 8.6% for C1, 0.49% for C2 and C3 (0.53% appears only with P1–W4–C3, outside the 36).")

# ---- 17. response curves: corrected figure ----
s = S[17]
fig = HERE / "figs/response_curves.png"
fit(picture(s, 5, fig), fig, 9.3, 2.0, 1.30)
text(s, 3, "Reference P3–W0–C3, two-plant synthetic days, jobs fixed (Sim_figs/cooling_sim_frontier.csv). Response to water price, not a Pareto frontier.")
s.notes_slide.notes_text_frame.text = ("Each point is the optimal plan at one water value ($0–$50/m³). Labels give the cut in tower water and the extra "
    "electricity per m³ saved at $50: 45–61% and 59–76 kWh/m³. The cold day does not respond (already at minimum tower water). "
    "The earlier figure's dashed 60/85 kWh/m³ guides are removed.")

# ---- 18, 20: notes ----
S[18].notes_slide.notes_text_frame.text = ("Reference is not ground truth: agreement with it shows model consistency, not real-world accuracy. Optimality is "
    "over discrete controls and fixed assumptions. Equipment curves assumed. Scope 2 uses average factors. Water caps and margins tested in "
    "simulation (R3, R8); no India-specific groundwater simulations.")
S[20].notes_slide.notes_text_frame.text = ("Data roles. Fit: SPECpower (CPU, runs ≥ 2020), gpu_power_benchmark (github.com/dos-group/gpu_power_benchmark), "
    "USGS thermoelectric estimates (water regressions), EnergyPlus/ASHRAE 90.1 chiller curves. Inputs: Open-Meteo, NYISO, Azure LLM and "
    "Bitbrains traces (NYC, May 13–17, 2024). Checks: Almería pilot data, wet tower Zenodo 10806201 and combined-cooling CC-val campaign "
    "(Serrano et al. 2026, Zenodo 18756029): fits W4 and checks tower behavior, not a validation of the full model. Future: Ren water "
    "sustainability dataset (not used in the 36-model experiments).")

# ---- new backup: water-cap margins (copy of slide 17's layout), placed after slide 15 ----
src = S[17]
new = p.slides.add_slide(src.slide_layout)
for sh in list(new.shapes): sh._element.getparent().remove(sh._element)
for sh in src.shapes:
    if sh.shape_type != 13: new.shapes._spTree.append(copy.deepcopy(sh._element))   # text boxes only
fig = HERE / "figs/water_margins.png"
fit(new.shapes.add_picture(str(fig), 0, 0), fig, 9.3, 2.0, 1.40)
text(new, 2, "Backup: a planning margin closes the water-cap gap")
text(new, 3, "Robustness R8a (Robustness_figs/R8_water_margin.csv); P3, C3 fixed. Share of returned plans; no-plan cases excluded (3–6 per model at 20%).")
new.notes_slide.notes_text_frame.text = ("Each model plans to (1 − m) × the cap; the reference scores the plan against the true cap. Zero violations at "
    "12.5% for W3 and 20% for W2; W1 still breaks 13% at 20% (in hot-dry air it predicts 37 m³ for 57 m³). The margin's own cost is small "
    "(0.1–0.3 points median). Chosen on 9 days and tested on the 10th, margins succeed in 33–34 of 37 held-out cases: in-sample zero "
    "violations overstate reliability.")

# ==== Round 2: reviewer's second assessment (verified, communication-only changes) ====
# Slide 8: separate the CPU benchmark error from the dry-cooling load error
s = S[8]
text(s, 6, "CPU benchmark error", size=14)
for row in ((5, 6, 7), (8, 9, 10), (12, 13, 14), (15, 16, 17)):
    for sid, (l, w) in zip(row, ((0.65, 2.45), (3.15, 1.60), (4.85, 1.80))):
        sh = shp(s, sid); sh.left, sh.width = Inches(l), Inches(w)
text(s, 18, "P2 under-predicts the dry-cooling load by ~1% (6.6–7.4 kW), where its plan left ≤ 1.5 kW of slack.", size=20)

# Slide 9: controlled comparison (same 10 days, same models; only the cap changes) and counts
s = S[9]
text(s, 5, "Water priced, no cap: extra cost ≤ 0.21%, even with daily water errors up to 37%.")
text(s, 6, "Same 10 days with a daily cap on on-site water use: plans that break the cap")
for sid, t in ((9, "56%  (20/36)"), (12, "70%  (26/37)"), (15, "51%  (19/37)")):
    sh = shp(s, sid); sh.left, sh.width = Inches(9.45), Inches(3.25)
    text(s, sid, t, size=21)
text(s, 17, "Caps at 60–90% of uncapped use; 37 day-cap cases with a feasible reference plan; W1 found no plan once.")
text(s, 3, "Priced: Sim_figs/cooling_sim_totals.csv (synthetic + test/). Capped: Robustness R3 (R3_budget_*.csv). P3, C3 fixed; cap on daily on-site consumption.")
notes_ref(s, "50 s. Same 10 two-plant days (5 synthetic, 5 NYC), P3 and C3 fixed. Priced (tariffs + $10/m³ scarcity): W1–W3 plans cost at most "
             "0.21% more than the reference (W1 0.20%, W2 0.21%, W3 0.06%), although their daily water predictions are off by −37% to +26% "
             "(W1), −15% to +4% (W2), −10% to +4% (W3). Capped: daily cap on on-site consumption at 90/80/70/60% of the reference's uncapped "
             "use; the cold day allows only 90%, so 37 of 40 cases. Plans breaking the cap: W1 20 of 36 (worst +53%; no plan once), W2 26 of 37 "
             "(+20%), W3 19 of 37 (+12%); W4 36 of 36. Plans within the cap cost ≤ 0.27% more. Why: cost compares plans, so a level error "
             "cancels; a cap needs the level right, and the optimizer spends the cap to the last liter. A withdrawal cap gives the same result "
             "(withdrawal = 4/3 × consumption). A daily facility cap is not an aquifer model. Margins: backup.",
          spoken="The water experiments show a related effect. On the same ten days, when water is only priced, the simpler water models cost "
                 "almost nothing extra, even though their daily water predictions are off by up to a third. When we add a daily cap on on-site "
                 "water use, the same models break the cap in half or more of their plans. A model that is good enough for cost may not be good "
                 "enough for a binding limit. This illustrates why reliable water models become important when resource availability or permits "
                 "limit extraction.")

# Slide 10: make the intervention visible
text(S[10], 5, "Water value raised from $0 to $50/m³, workload fixed:")

# Slide 11: one scientific takeaway before the roadmap
s = S[11]
for sid in (5, 7, 9, 11, 12): shp(s, sid).top = shp(s, sid).top + Inches(1.0)
for sid in (6, 8, 10):
    sh = shp(s, sid); sh.top = Inches(3.20); sh.height = Inches(1.45)
take = copy.deepcopy(shp(s, 13)._element); shp(s, 13)._element.addprevious(take)
tk = next(sh for sh in s.shapes if sh._element is take)
tk.top, tk.height = Inches(1.45), Inches(0.75)
tf = tk.text_frame
for extra in tf.paragraphs[1:]: extra._p.getparent().remove(extra._p)
for r in tf.paragraphs[0].runs[1:]: r._r.getparent().remove(r._r)
tf.paragraphs[0].runs[0].text = "What we learned: model detail must match the question, the decisions and the limits."
tf.paragraphs[0].runs[0].font.size = Pt(23)
text(s, 3, "J-WAFS project description; Project Summary; Robustness results.")

# Slide 7 notes: every model solves the same problem
s = S[7]
s.notes_slide.notes_text_frame.text = s.notes_slide.notes_text_frame.text.replace(
    "REFERENCE / Q&A ONLY (not spoken):\n", "REFERENCE / Q&A ONLY (not spoken):\nEvery model solves the same hourly problem (same days, prices, limits); only its equations differ. ", 1)

# Backup margins: honest title
text(new, 2, "Backup: planning margins reduce water-cap violations")

# Backup conclusions table: same-day priced regret
tbl = shp(S[15], 5).table
tbl.cell(2, 1).text_frame.paragraphs[0].runs[0].text = "Priced: regret ≤ 0.21% (same 10 days). Capped: W1–W3 break the cap in 51–70% of plans."

# ==== Round 3: reviewer's final pass (surgical) ====
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn
from lxml import etree
GRAYC = RGBColor(0x6D, 0x6D, 0x6D)

def spoken_replace(sl, old, new):
    tf = sl.notes_slide.notes_text_frame
    t = tf.text; assert old in t, old[:40]; tf.text = t.replace(old, new, 1)

def line(sl, x1, y1, x2, y2, arrow=False):
    c = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = GRAYC; c.line.width = Pt(2.25)
    if arrow:
        ln = c.line._get_or_add_ln()
        ln.append(etree.SubElement(ln, qn("a:tailEnd"), type="triangle", w="med", len="med"))
    return c

# Slide 3: upstream water can be elsewhere
spoken_replace(S[3], "from water consumed in electricity generation.", "from water consumed in electricity generation, often in other places.")

# Slide 4: electricity also powers cooling; wet cooling needs a water supply
s = S[4]
wl = shp(s, 16); wl.top = Inches(2.93); text(s, 16, "↑ Computational workloads")
line(s, 2.27, 1.55, 2.27, 1.30); line(s, 2.27, 1.30, 10.81, 1.30); line(s, 10.81, 1.30, 10.81, 1.53, arrow=True)
lab = copy.deepcopy(shp(s, 26)._element); shp(s, 26)._element.addnext(lab)
lb = next(sh for sh in s.shapes if sh._element is lab)
lb.left, lb.top, lb.width, lb.height = Inches(4.6), Inches(1.0), Inches(3.7), Inches(0.3)
lb.text_frame.paragraphs[0].runs[0].text = "electricity also powers cooling"
arr = copy.deepcopy(shp(s, 8)._element); shp(s, 19)._element.addprevious(arr)
ar = next(sh for sh in s.shapes if sh._element is arr); ar.left, ar.top = Inches(5.62), Inches(4.27)
wat = copy.deepcopy(shp(s, 21)._element); shp(s, 21)._element.addnext(wat)
wt = next(sh for sh in s.shapes if sh._element is wat)
wt.left, wt.top, wt.width, wt.height = Inches(3.95), Inches(4.20), Inches(1.62), Inches(0.49)
wt.text_frame.paragraphs[0].runs[0].text = "Water supply"
spoken_replace(s, "Removing the heat requires cooling equipment, which also consumes electricity.",
               "Removing the heat requires cooling equipment, which also consumes electricity, and a wet tower needs a water supply.")

# Slide 5: concrete dataset names
s = S[5]
text(s, 10, "SPECpower and GPU benchmarks: load levels; seconds-scale GPU data")
text(s, 12, "Equipment curves (EnergyPlus) and pilot-tower test points")
text(s, 14, "USGS power-plant estimates (monthly); facility reports (often annual)")

# Slide 8: an IT power error becomes a cooling violation
s = S[8]
text(s, 18, "P2's IT power error becomes a ~1% under-prediction of dry-cooling load (6.6–7.4 kW), where its plan left ≤ 1.5 kW of slack.", size=20)
spoken_replace(s, "In one example, the dry-cooling load was underestimated by around seven kilowatts, while the remaining capacity was less than two.",
               "In one example, its IT power error made the dry-cooling load about seven kilowatts higher than predicted, while the remaining capacity was less than two. An error in one layer breaks a limit in another.")

# Slide 9: controls and reference stated; precise wording on why cost hides level errors
s = S[9]
text(s, 17, "Same days, prices, workloads, capacities and decisions; only the water term changes ($10/m³ price → cap at 60–90% of uncapped use). "
            "37 day-cap cases; W1 no plan once. Errors are vs the simulated reference.", size=14)
fn = shp(s, 17); fn.top, fn.height = Inches(6.36), Inches(0.62)
spoken_replace(s, "Why: cost compares plans, so a level error cancels; a cap needs the level right,",
               "Why: a water error that shifts all candidate plans alike barely changes which plan is cheapest; a cap needs the level right,")

# Slide 10: define the two water metrics
text(S[10], 11, "Withdrawal: water taken from a source. Consumption: water not returned (evaporated). Cold day unchanged; average grid factors.", size=15)

# Slide 11: say the takeaway first
spoken_replace(S[11], "So far, we have built modular models,",
               "What we have learned is that the necessary model detail depends on the question, the decisions and the resource limits. So far, we have built modular models,")

spoken_replace(S[11], " These are not measured results for India.", "")
spoken_replace(S[11], ", accounting for competing users and local resource availability.", ", including competing users.")
# ---- order and slide numbers ----
ids = p.slides._sldIdLst
items = list(ids); new_el = items[-1]
order = items[:15] + [new_el] + items[15:-1]
for e in items: ids.remove(e)
for e in order: ids.append(e)
for n, sl in enumerate(p.slides, 1):
    for sh in sl.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip().isdigit() and sh.left > Inches(12):
            sh.text_frame.paragraphs[0].runs[0].text = str(n)

out = HERE / "JWAFS_draft_v3.pptx"
p.save(out); print("saved", out.name, len(p.slides), "slides")
