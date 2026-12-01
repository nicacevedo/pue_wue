"""Build JWAFS_draft_v5.pptx from the approved revision (revised_docs/latest_revision/JWAFS_draft_v4_approved.pptx).
- All equations: one renderer, Computer Modern, one fixed scale (~17 pt), colored by role; horizon written as T (and H).
- Slide 7: optimization model as a 3-step build in a table layout (family title + meaning | equation).
- Slide 6 and backup 12: models in tables with typeset forms. Backups 13-14 rebuilt in the same style.
- Figures regenerated in Arial with larger text (figs/make_figs.py).
Run:  python figs/make_figs.py && python figs/make_eqs.py && python build_v5.py"""
import copy
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR

HERE = Path(__file__).resolve().parent
EQ, FIG = HERE / "figs/eq", HERE / "figs"
SCALE = 0.00425                                          # inches per equation pixel, identical for every equation
p = Presentation(HERE / "revised_docs/latest_revision/JWAFS_draft_v4_approved.pptx")
S = {i + 1: s for i, s in enumerate(p.slides)}
DARK, GRAY, RULE = RGBColor(0x1E, 0x1E, 0x1E), RGBColor(0x5F, 0x5F, 0x5F), RGBColor(0xC8, 0xC8, 0xC8)


def shp(sl, sid): return next(sh for sh in sl.shapes if sh.shape_id == sid)


def tbox(sl, x, y, w, h, txt, size=17, bold=False, color=DARK):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame; tf.word_wrap = True
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"): setattr(tf, side, 0)
    lines = txt.split("\n")
    for k, line in enumerate(lines):
        para = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        r = para.add_run(); r.text = line
        r.font.name, r.font.size, r.font.bold, r.font.color.rgb = "Arial", Pt(size), bold, color
    return tb


def eqimg(sl, name, x, y, center_h=None):
    path = EQ / f"{name}.png"; w, h = Image.open(path).size
    W, Hh = w * SCALE, h * SCALE
    if center_h is not None: y = y + (center_h - Hh) / 2
    sl.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(W), Inches(Hh))
    return Hh


def rule(sl, y, x0=0.65, x1=12.68):
    ln = sl.shapes.add_connector(1, Inches(x0), Inches(y), Inches(x1), Inches(y)); ln.line.color.rgb = RULE; ln.line.width = Pt(0.75)


def clear(sl, keep=(2, 3, 4)):
    for sh in list(sl.shapes):
        if sh.shape_id not in keep: sh._element.getparent().remove(sh._element)


def set_text(sl, sid, txt):
    tf = shp(sl, sid).text_frame
    for extra in tf.paragraphs[1:]: extra._p.getparent().remove(extra._p)
    runs = tf.paragraphs[0].runs
    for r in runs[1:]: r._r.getparent().remove(r._r)
    runs[0].text = txt


def duplicate(src):
    new = p.slides.add_slide(src.slide_layout)
    for sh in list(new.shapes): sh._element.getparent().remove(sh._element)
    for sh in src.shapes:
        if sh.shape_type != 13: new.shapes._spTree.append(copy.deepcopy(sh._element))
    return new


def replace_picture(sl, sid, path, fit="width"):
    pic = shp(sl, sid); w, h = Image.open(path).size
    old = pic._element.blipFill.blip.rEmbed
    _, rId = pic.part.get_or_add_image_part(str(path)); pic._element.blipFill.blip.rEmbed = rId
    if old != rId: pic.part.drop_rel(old)
    if fit == "width": pic.height = int(pic.width * h / w)
    else: pic.width = int(pic.height * w / h)
    return pic


def table_rows(sl, rows, y0, label_w=2.15, x_eq=2.95, pad=0.13, label_size=17):
    """rows: (title, meaning, [eq names or ('text', str, size)]). Draws a ruled two-column table; returns bottom y."""
    y = y0
    for title, meaning, items in rows:
        hs = []
        for it in items:
            if isinstance(it, tuple): hs.append(0.36 if it[2] >= 15 else 0.28)
            else: hs.append(Image.open(EQ / f"{it}.png").size[1] * SCALE)
        h_eq = sum(hs) + 0.04 * (len(hs) - 1)
        h_lab = 0.32 + (0.24 if meaning else 0)
        h = max(h_eq, h_lab)
        tbox(sl, 0.65, y + pad + (h - h_lab) / 2, label_w, 0.3, title, label_size, bold=True)
        if meaning: tbox(sl, 0.65, y + pad + (h - h_lab) / 2 + 0.32, label_w, 0.25, meaning, 12, color=GRAY)
        yy = y + pad + (h - h_eq) / 2
        for it, hh in zip(items, hs):
            if isinstance(it, tuple): tbox(sl, x_eq, yy, 12.68 - x_eq, hh, it[1], it[2], color=GRAY if it[2] < 15 else DARK)
            else: eqimg(sl, it, x_eq, yy)
            yy += hh + 0.04
        y += h + 2 * pad
        rule(sl, y)
    return y


# ================= slide 7: optimization model, 3-step build =================
ROWS7 = [
    ("Objective", "daily cost", ["objective_s"]),
    ("Decisions", "hourly, green", ["decisions_s", ("text", "batch work · GPU training on/off · wet share · free cooling · tower approach", 13)]),
    ("Workload", "arrive, then meet deadline", ["workload_s", ("text", "B = CPU batch (deadline 12 h); G = GPU training (20 h per day)", 13)]),
    ("Capacity", "equipment limits", ["capacity_s"]),
    ("Physics", "model m = (P, C, W)", ["physics_s"]),
    ("Water cap", "separate experiment", ["watercap_s"]),
    ("Evaluation", "same for all models", [("text", "Re-score each plan with the reference R = P3–W0–C3: limits met? regret (extra cost)?", 17)]),
]
STAGES = [2, 4, 7]                                          # rows shown after each click
b1, b2 = S[7], S[8]
for sl in (b1, b2): clear(sl)
b3 = duplicate(b1)
builds = [b1, b2, b3]
for sl, n in zip(builds, STAGES):
    rule(sl, 1.42)
    bottom = table_rows(sl, ROWS7[:n], 1.42, pad=0.06)
    eqimg(sl, "legend", 12.68 - Image.open(EQ / "legend.png").size[0] * SCALE, 1.03)
b3_note = tbox(b3, 0.65, bottom + 0.05, 12.0, 0.25, "As simulated: T = 24 h, Δt = 1 h; all work done by t = T; training pauses free. "
               "Full model and planned extensions: backups 13–14.", 13, color=GRAY)
NOTES7 = ("55 s — SPOKEN SCRIPT\n"
          "Every model solves the same hourly problem: minimize the day's electricity and water cost. The decisions, in green, are when batch "
          "work and GPU training run, the wet/dry split, free cooling and the tower approach. [click] Work cannot run before it arrives and must "
          "finish by its deadline, within CPU, power and cooling capacity. [click] Physics: each model maps decisions and weather to power, heat and "
          "water; only this part changes between models. A daily water cap is a separate experiment. Then the detailed reference re-scores every plan.\n\n")
ref7 = b1.notes_slide.notes_text_frame.text.split("REFERENCE / Q&A ONLY (not spoken):", 1)
b1.notes_slide.notes_text_frame.text = NOTES7 + "REFERENCE / Q&A ONLY (not spoken):" + (ref7[1] if len(ref7) > 1 else "")
for k, sl in enumerate(builds[1:], 2):
    sl.notes_slide.notes_text_frame.text = f"Build step {k} of 3 (same slide 7). Script on step 1."

# ================= slide 6: relationships typeset in the table =================
s = S[6]
for sid in (9, 10, 11): shp(s, sid)._element.getparent().remove(shp(s, sid)._element)
tf6 = next(sh for sh in s.shapes if sh.has_table); t6 = tf6.table
for c, w in zip(t6.columns, (1.75, 3.95, 2.20, 4.10)): c.width = Inches(w)
y = tf6.top / 914400 + t6.rows[0].height / 914400
for r, name in zip(range(1, 4), ("rel_P", "rel_C", "rel_W")):
    h = t6.rows[r].height / 914400
    eqimg(s, name, 0.65 + 1.75 + 0.1, y, center_h=h); y += h

# ================= backup 12: models in a table =================
s = S[13]; clear(s)
set_text(s, 2, "Backup: model families")
eqimg(s, "legend_fit", 12.68 - Image.open(EQ / "legend_fit.png").size[0] * SCALE, 1.03)
src = next(sh for sh in S[11].shapes if sh.has_table)          # slide 10 table style
el = copy.deepcopy(src._element); s.shapes._spTree.append(el)
tf = next(sh for sh in s.shapes if sh._element is el); tbl = tf.table
MODELS = [("Model", "Form", "What it captures"),
          ("P1", "P1", "linear in load (SPECpower, GPU benchmark)"), ("P2", "P2", "adds curvature"),
          ("P3", "P3", "near-idle slope change; reference"),
          ("C1", "C1", "constant chiller efficiency; no free cooling"), ("C2", "C2", "wet-bulb efficiency; tower free cooling"),
          ("C3", "equipment curves (EnergyPlus) + tower model", "staging, part load, fan power; reference"),
          ("W1", "W1", "heat only (USGS fit)"), ("W2", "W2", "+ weather intercept"), ("W3", "W3", "weather × heat"),
          ("W0", "Braun ε-NTU cooling-tower evaporation", "tower physics; reference")]
while len(tbl.rows) < len(MODELS): tbl._tbl.append(copy.deepcopy(tbl._tbl.tr_lst[-1]))
for c, w in zip(tbl.columns, (1.0, 7.15, 3.85)): c.width = Inches(w)
tf.left, tf.top = Inches(0.65), Inches(1.40)
RH = 0.43
for r, row in enumerate(MODELS):
    tbl.rows[r].height = Inches(RH)
    for c, txt in enumerate(row):
        cell = tbl.cell(r, c).text_frame
        for extra in cell.paragraphs[1:]: extra._p.getparent().remove(extra._p)
        runs = cell.paragraphs[0].runs
        for x in runs[1:]: x._r.getparent().remove(x._r)
        is_eq = c == 1 and r > 0 and (EQ / f"{txt}.png").exists()
        (runs[0] if runs else cell.paragraphs[0].add_run()).text = "" if is_eq else txt
        for run in cell.paragraphs[0].runs: run.font.size = Pt(15 if r else 16); run.font.name = "Arial"
        tbl.cell(r, c).vertical_anchor = MSO_ANCHOR.MIDDLE
for r, row in enumerate(MODELS):
    if r and (EQ / f"{row[1]}.png").exists(): eqimg(s, row[1], 0.65 + 1.0 + 0.1, 1.40 + RH * r, center_h=RH)
yb = 1.40 + RH * len(MODELS) + 0.18
eqimg(s, "balances", 0.75, yb)
tbox(s, 4.6, yb + 0.04, 8.0, 0.3, "heat carried by water; tower makeup = evaporation + blowdown + drift", 13, color=GRAY)
set_text(s, 3, "Project Summary, Appendix A; Chiller to Flow to Heat to Power. P4 (with activity data) and W4 (pilot tower) are outside the 36.")

# ================= backup 13: model as simulated =================
s = S[14]; clear(s)
eqimg(s, "legend", 12.68 - Image.open(EQ / "legend.png").size[0] * SCALE, 1.03)
rule(s, 1.38)
table_rows(s, [("Objective", "", ["objective_s"]), ("Workload", "", ["workload_s"]), ("Capacity", "", ["capacity_s"]),
               ("Physics", "", ["physics_s"]), ("Water cap", "R3/R8 only", ["watercap_s"]), ("Domains", "", ["domains_s"]),
               ("Regret", "feasible plans", ["regret_s"])], 1.38, pad=0.07)
tbox(s, 0.65, 6.66, 12.0, 0.3, "T = 24 h, Δt = 1 h; λ, x in fleet-load-hours (CPU) and pool-hours (GPU); P, Q in kW; V in L; c^E in $/kWh, c_w in $/m³.", 12, color=GRAY)

# ================= backup 14: planned extensions =================
s = S[15]; clear(s)
eqimg(s, "legend", 12.68 - Image.open(EQ / "legend.png").size[0] * SCALE, 1.03)
rule(s, 1.38)
table_rows(s, [("Restart cost", "each pause costs δ h", ["ext_r1", "ext_r2"]),
               ("Carry-over", "no midnight cut-off", ["ext_c1", "ext_c2",
                ("text", "Keep the first T hours; unfinished work carries to the next day with its original deadline (earliest deadline first).", 13)])],
           1.38, pad=0.14)
tbox(s, 0.65, 5.55, 12.0, 0.7, "Why it matters: the results shown finish everything by t = T and treat pauses as free, so late-arriving batch "
     "gets a shorter window and training flexibility is optimistic.", 16)

# ================= figures: Arial, larger text =================
def pic_id(sl): return next(sh for sh in sl.shapes if sh.shape_type == 13).shape_id
replace_picture(S[9], pic_id(S[9]), FIG / "p2_headroom.png")
replace_picture(S[17], pic_id(S[17]), FIG / "combos.png")
replace_picture(S[19], pic_id(S[19]), FIG / "water_margins.png")
replace_picture(S[20], pic_id(S[20]), FIG / "weather.png", fit="height")
replace_picture(S[21], pic_id(S[21]), FIG / "response_curves.png")

# ================= all text Arial (safety) =================
for sl in p.slides:
    for sh in sl.shapes:
        frames = [sh.text_frame] if sh.has_text_frame else []
        if getattr(sh, "has_table", False) and sh.has_table: frames += [c.text_frame for r in sh.table.rows for c in r.cells]
        for tf in frames:
            for para in tf.paragraphs:
                for r in para.runs: r.font.name = "Arial"

# ================= order (build 3 right after build 2) and logical slide numbers =================
ids = p.slides._sldIdLst; items = list(ids)
els = [x._element for x in p.slides]
b3id = items[els.index(b3._element)]
rest = [e for e in items if e is not b3id]
i8 = rest.index(items[7])
order = rest[:i8 + 1] + [b3id] + rest[i8 + 1:]
for e in items: ids.remove(e)
for e in order: ids.append(e)
num = 0
bset = {b._element for b in builds}
for sl in p.slides:
    if sl._element in bset: num = 7
    else: num += 1
    for sh in sl.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip().isdigit() and sh.left > Inches(12):
            sh.text_frame.paragraphs[0].runs[0].text = str(num)
out = HERE / "JWAFS_draft_v5.pptx"; p.save(out); print("saved", out.name, len(p.slides), "slides")
