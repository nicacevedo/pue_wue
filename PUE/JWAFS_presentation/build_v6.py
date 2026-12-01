"""Build JWAFS_draft_v6.pptx (= v5 with native, editable PowerPoint equations; image fallback for other viewers) from the approved revision (revised_docs/latest_revision/JWAFS_draft_v4_approved.pptx).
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
import sys; sys.path.insert(0, str(Path(__file__).resolve().parent)); import omml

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
    if name in omml.EQS: omml.math_shape(sl, name, x, y, W, Hh, path)      # editable equation (+ picture fallback)
    else: sl.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(W), Inches(Hh))
    return Hh


def legend(sl, fitted=False, y=1.03):
    """Editable colored legend (Arial), right-aligned at the slide margin."""
    items = [("decision", "2E7D32"), ("input", "1F5FA8"), ("constant", "B23A2E")] + ([("fitted", "7B3F9E")] if fitted else []) + [("computed", "111111")]
    tb = sl.shapes.add_textbox(Inches(6.68), Inches(y), Inches(6.0), Inches(0.3)); tf = tb.text_frame
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"): setattr(tf, side, 0)
    from pptx.enum.text import PP_ALIGN
    para = tf.paragraphs[0]; para.alignment = PP_ALIGN.RIGHT
    for k, (w, col) in enumerate(items):
        rr = para.add_run(); rr.text = ("    " if k else "") + w
        rr.font.name, rr.font.size, rr.font.color.rgb = "Arial", Pt(14), RGBColor.from_string(col)


DARKRULE, LIGHTRULE = RGBColor(0x40, 0x40, 0x40), RGBColor(0xD0, 0xD0, 0xD0)


def rule(sl, y, x0=0.65, x1=12.68, strong=False):
    ln = sl.shapes.add_connector(1, Inches(x0), Inches(y), Inches(x1), Inches(y))
    ln.line.color.rgb = DARKRULE if strong else LIGHTRULE; ln.line.width = Pt(1.25 if strong else 0.5)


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
        h_eq = sum(hs) + 0.08 * (len(hs) - 1)
        h_lab = 0.32 + (0.24 if meaning else 0)
        h = max(h_eq, h_lab)
        tbox(sl, 0.65, y + pad + (h - h_lab) / 2, label_w, 0.3, title, label_size, bold=True)
        if meaning: tbox(sl, 0.65, y + pad + (h - h_lab) / 2 + 0.32, label_w, 0.25, meaning, 12, color=GRAY)
        yy = y + pad + (h - h_eq) / 2
        for it, hh in zip(items, hs):
            if isinstance(it, tuple): tbox(sl, x_eq, yy, 12.68 - x_eq, hh, it[1], it[2], color=GRAY if it[2] < 15 else DARK)
            else: eqimg(sl, it, x_eq, yy)
            yy += hh + 0.08
        y += h + 2 * pad
        rule(sl, y, strong=(title == rows[-1][0]))
    return y


# ================= slide 7: optimization model, 3-step build =================
ROWS7 = [
    ("Objective", "cost + water penalty", ["objective_s", ("text", "Water weight = tariff cᵂ ($3.5/m³) + scarcity penalty σ ($10/m³ baseline; 0 in cap runs; $0–50 on slide 10)", 13)]),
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
    rule(sl, 1.30, strong=True)
    bottom = table_rows(sl, ROWS7[:n], 1.30, pad=0.045)
    legend(sl, y=0.98)
set_text(b3, 3, "As simulated: T = 24 h, Δt = 1 h; all work done by t = T; training pauses free. Full model and planned extensions: backups 13–14. "
                "Source: Project Summary §3; Mini report.")
NOTES7 = ("55 s — SPOKEN SCRIPT\n"
          "Every model solves the same hourly problem: minimize the day's electricity and water cost. The decisions, in green, are when batch "
          "work and GPU training run, the wet/dry split, free cooling and the tower approach. [click] Work cannot run before it arrives and must "
          "finish by its deadline, within CPU, power and cooling capacity. [click] Physics: each model maps decisions and weather to power, heat and "
          "water; only this part changes between models. A daily water cap is a separate experiment. Then the detailed reference re-scores every plan.\n\n")
ref7 = b1.notes_slide.notes_text_frame.text.split("REFERENCE / Q&A ONLY (not spoken):", 1)
b1.notes_slide.notes_text_frame.text = NOTES7 + "REFERENCE / Q&A ONLY (not spoken):\n" + (
    "Δt = 1 h; P in kW; V^con in m³ consumed per hour; c^E in $/kWh. Water weight c^W + σ in $/m³: c^W = $3.5/m³ "
    "($2 intake × 4/3 + $2.5 discharge × 1/3 per m³ consumed, COC 4); σ = scarcity penalty, $10/m³ baseline (13.5 total), 0 in the "
    "water-cap runs, swept $0–50 for the trade-off (slide 10). Sweeping σ traces the electricity–water trade-off. Admissible controls Z_m, A_m "
    "depend on the cooling model. Discrete dynamic programming: optimal over the discretized choices. Backup 13: full model; backup 14: planned extensions.")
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
legend(s, fitted=True)
src = next(sh for sh in S[11].shapes if sh.has_table)          # slide 10 table style
el = copy.deepcopy(src._element); s.shapes._spTree.append(el)
tf = next(sh for sh in s.shapes if sh._element is el); tbl = tf.table
MODELS = [("Model", "Form", "What it captures"),
          ("P1", "P1", "linear in load"), ("P2", "P2", "adds curvature"),
          ("P3", "P3", "near-idle slope change; reference"),
          ("C1", "C1", "constant efficiency; no free cooling"), ("C2", "C2", "wet-bulb efficiency; free cooling"),
          ("C3", "EnergyPlus chiller curves + tower model", "staging, part load, fans; reference"),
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
        tbl.cell(r, c).margin_top = tbl.cell(r, c).margin_bottom = Inches(0.02)
for r, row in enumerate(MODELS):
    if r and (EQ / f"{row[1]}.png").exists(): eqimg(s, row[1], 0.65 + 1.0 + 0.1, 1.40 + RH * r, center_h=RH)
yb = 1.40 + RH * len(MODELS) + 0.18
eqimg(s, "balances", 0.75, yb)
tbox(s, 4.6, yb + 0.04, 8.0, 0.3, "heat carried by water; tower makeup = evaporation + blowdown + drift", 13, color=GRAY)
set_text(s, 3, "Project Summary, Appendix A. P fits: SPECpower, GPU benchmark; W fits: USGS. P4 (activity data) and W4 (pilot tower) are outside the 36.")

# ================= backup 13: model as simulated =================
s = S[14]; clear(s)
legend(s)
rule(s, 1.38, strong=True)
table_rows(s, [("Objective", "", ["objective_s"]), ("Workload", "", ["workload_s"]), ("Capacity", "", ["capacity_s"]),
               ("Physics", "", ["physics_s"]), ("Water cap", "R3/R8 only", ["watercap_s"]), ("Domains", "", ["domains_s"]),
               ("Regret", "feasible plans", ["regret_s"])], 1.38, pad=0.07)
tbox(s, 0.65, 6.66, 12.0, 0.3, "T = 24 h, Δt = 1 h; work in fleet-load-hours (CPU) and pool-hours (GPU); power and heat in kW; water in m³; cᴱ in $/kWh; cᵂ, σ in $/m³.", 12, color=GRAY)

# ================= backup 14: planned extensions =================
s = S[15]; clear(s)
legend(s)
rule(s, 1.38, strong=True)
table_rows(s, [("Restart cost", "each pause costs δ h", ["ext_r1", "ext_r2"]),
               ("Carry-over", "no midnight cut-off", ["ext_c1", "ext_c2",
                ("text", "Keep the first T hours; unfinished work carries to the next day with its original deadline (earliest deadline first).", 13)])],
           1.38, pad=0.14)
tbox(s, 0.65, 4.95, 12.0, 0.7, "Why it matters: the results shown finish everything by t = T and treat pauses as free, so late-arriving batch "
     "gets a shorter window and training flexibility is optimistic.", 16)

# ================= figures: Arial, larger text =================
def pic_id(sl): return next(sh for sh in sl.shapes if sh.shape_type == 13).shape_id
replace_picture(S[9], pic_id(S[9]), FIG / "p2_headroom.png")
replace_picture(S[17], pic_id(S[17]), FIG / "combos.png")
replace_picture(S[19], pic_id(S[19]), FIG / "water_margins.png")
replace_picture(S[20], pic_id(S[20]), FIG / "weather.png", fit="height")
replace_picture(S[21], pic_id(S[21]), FIG / "response_curves.png")

# backup "which conclusions depend on model detail?": one font size in the table
tq = next(sh for sh in S[18].shapes if getattr(sh, "has_table", False) and sh.has_table).table
for ri, row in enumerate(tq.rows):
    for c in row.cells:
        for para in c.text_frame.paragraphs:
            for rr in para.runs: rr.font.size = Pt(16 if ri == 0 else 15)

# slide 11: a little air between the takeaway and the table
t11 = next(sh for sh in S[12].shapes if getattr(sh, "has_table", False) and sh.has_table); t11.top = t11.top + Inches(0.12)
for sid in (7, 8): shp(S[12], sid).top = shp(S[12], sid).top + Inches(0.18)

# slide 4: name the model behind each part (links to slide 6)
for sid, t in ((9, "IT equipment (P)"), (12, "Cooling system (C, W)")): set_text(S[4], sid, t)
tf4 = S[4].notes_slide.notes_text_frame
tf4.text = tf4.text + " Model mapping: IT equipment → P (load to IT power); cooling system → C (heat to cooling power and rejected heat) and W (rejected heat to water). Details of the simulated facility: backup."
# slide 10: same name as in the objective
set_text(S[11], 5, "Scarcity penalty σ raised from $0 to $50/m³ (plus tariffs); workload fixed.")

# new backup: the simulated facility (after "model families")
fac = duplicate(S[13]); clear(fac)
set_text(fac, 2, "Backup: the simulated facility")
set_text(fac, 3, "cooling_sim.py (Nov 27). Hypothetical ~2 MW site; values are modeling assumptions, not a real facility.")
srcT = next(sh for sh in S[11].shapes if sh.has_table)
el = copy.deepcopy(srcT._element); fac.shapes._spTree.append(el)
ft = next(sh for sh in fac.shapes if sh._element is el); tb = ft.table
FAC = [("Part", "In the model", "Key values"),
       ("Electricity supply", "Grid → transformers → UPS → PDU; fixed site load", "Losses: PDU 2%, UPS 3%, transformers 1.5%; fixed load 30 kW; power limit 2,550 kW"),
       ("IT equipment", "CPU servers (web + batch); GPU inference pool; GPU training pool; network and storage", "CPU: 900 Intel, 900 AMD, 150 Ampere; inference: 2,048 GPUs; training: 1,536 GPUs; IT peak 2,013 kW"),
       ("Cooling: heat removal", "Hall fans; chilled-water loop; chillers (4 per plant, ≥ 25% part load)", "Chilled water 12 °C supply, 6 K rise; capacity 1.2 × peak heat"),
       ("Cooling: heat rejection", "Wet plant: tower + plate-HX free cooling. Dry plant: air-cooled chillers + dry free-cooling coil", "50/50 wet/dry (tower-only runs: all wet); condenser water 18–32 °C; cycles of concentration 4")]
while len(tb.rows) > len(FAC): tb._tbl.remove(tb._tbl.tr_lst[-1])
for c, w in zip(tb.columns, (2.35, 4.85, 4.8)): c.width = Inches(w)
ft.left, ft.top = Inches(0.65), Inches(1.45)
for r, row in enumerate(FAC):
    for c, txt in enumerate(row):
        cell = tb.cell(r, c).text_frame
        for extra in cell.paragraphs[1:]: extra._p.getparent().remove(extra._p)
        runs = cell.paragraphs[0].runs
        for x in runs[1:]: x._r.getparent().remove(x._r)
        (runs[0] if runs else cell.paragraphs[0].add_run()).text = txt
        for run in cell.paragraphs[0].runs:
            run.font.size = Pt(18 if r == 0 else 16); run.font.bold = (r == 0 or c == 0)
fac.notes_slide.notes_text_frame.text = ("Backup only. IT → P models; cooling → C models (chillers, free cooling, fans, pumps); heat rejection → W models "
    "(tower evaporation). GPU node power = 1.5 × GPU power (host CPUs, memory, NICs, fans); network and storage add 7% of IT power.")

# ================= tables: one academic style (header band; dark top/header/bottom rules; light row rules) =================
from lxml import etree as _et
_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
def _ln(tag, color=None, w=0):
    el = _et.SubElement(_et.Element("x"), f"{{{_A}}}{tag}")
    if color is None:
        el.set("w", "0"); _et.SubElement(el, f"{{{_A}}}noFill")
    else:
        el.set("w", str(w)); el.set("cap", "flat"); el.set("cmpd", "sng"); el.set("algn", "ctr")
        sf = _et.SubElement(el, f"{{{_A}}}solidFill"); _et.SubElement(sf, f"{{{_A}}}srgbClr").set("val", color)
        _et.SubElement(el, f"{{{_A}}}prstDash").set("val", "solid")
    return el
def booktabs(tbl):
    n = len(tbl.rows); DK, LT = ("404040", 15875), ("D0D0D0", 6350)
    for r in range(n):
        top = DK if r <= 1 else LT
        bot = DK if r in (0, n - 1) else LT
        for c in range(len(tbl.columns)):
            tcPr = tbl.cell(r, c)._tc.get_or_add_tcPr()
            for ch in list(tcPr):
                if ch.tag.split("}")[1] in ("lnL", "lnR", "lnT", "lnB", "solidFill", "noFill", "gradFill"): tcPr.remove(ch)
            fill = _et.Element(f"{{{_A}}}solidFill") if r == 0 else _et.Element(f"{{{_A}}}noFill")
            if r == 0: _et.SubElement(fill, f"{{{_A}}}srgbClr").set("val", "F2F2F2")
            for i, el in enumerate([_ln("lnL"), _ln("lnR"), _ln("lnT", *top), _ln("lnB", *bot), fill]): tcPr.insert(i, el)
for sl in p.slides:
    for sh in sl.shapes:
        if getattr(sh, "has_table", False) and sh.has_table: booktabs(sh.table)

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
fid = items[els.index(fac._element)]; order.remove(fid); order.insert(order.index(items[14]) + 1, fid)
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
out = HERE / "JWAFS_draft_v6.pptx"; p.save(out); print("saved", out.name, len(p.slides), "slides")
