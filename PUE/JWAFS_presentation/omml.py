"""Native, editable PowerPoint equations (Office Math / OMML), colored by role.
Each equation is inserted the way PowerPoint itself stores it: an mc:AlternateContent whose Choice is a text box with
a14:m math (editable in PowerPoint: double-click), and whose Fallback is a picture of the same equation (shown by
Keynote, LibreOffice and PDF exporters). Colors: decision green, input blue, constant red, fitted purple, computed black."""
import copy
from lxml import etree
from pptx.util import Inches

NS = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main",
      "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
      "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
      "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
      "a14": "http://schemas.microsoft.com/office/drawing/2010/main"}
D, I, K, F, A = "2E7D32", "1F5FA8", "B23A2E", "7B3F9E", "111111"
SIZE = 1700                                   # 17 pt


def q(tag):
    pre, t = tag.split(":"); return "{%s}%s" % (NS[pre], t)


def E(tag, *kids, **attrs):
    pre = tag.split(":")[0]
    nsmap = {pre: NS[pre]}
    if tag == "mc:Choice": nsmap["a14"] = NS["a14"]
    if tag == "mc:AlternateContent": nsmap.update({"a14": NS["a14"], "m": NS["m"], "r": NS["r"]})
    el = etree.Element(q(tag), nsmap=nsmap)
    for k, v in attrs.items(): el.set(q(k.replace("_", ":", 1)) if "_" in k else k, v)
    for c in kids:
        if isinstance(c, (list, tuple)): el.extend(c)
        elif c is not None: el.append(c)
    return el


def r(text, color=A, sty=None, nor=False):
    """One math run. sty: None (math default: italic letters), 'p' upright, 'b' bold upright. nor: ordinary text."""
    mrpr = None
    if sty or nor:
        mrpr = E("m:rPr")
        if nor: mrpr.append(E("m:nor"))
        if sty: mrpr.append(E("m:sty", m_val=sty))
    arpr = E("a:rPr", E("a:solidFill", E("a:srgbClr", val=color)),
             E("a:latin", typeface="Cambria Math", panose="02040503050406030204", pitchFamily="18", charset="0"),
             lang="en-US", sz=str(SIZE))
    if sty is None and not nor: arpr.set("i", "1")
    t = E("m:t"); t.text = text
    if text != text.strip(): t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    return E("m:r", mrpr, arpr, t)


def up(text, color=A): return r(text, color, sty="p")
def txt(text, color=A): return r(text, color, nor=True)
def bold(text, color=A): return r(text, color, sty="b")
def grp(*kids): return list(kids)
def sub(e, s): return E("m:sSub", E("m:e", e), E("m:sub", s))
def sup(e, s): return E("m:sSup", E("m:e", e), E("m:sup", s))
def subsup(e, s, p): return E("m:sSubSup", E("m:e", e), E("m:sub", s), E("m:sup", p))
def ctrl(): return E("m:ctrlPr", E("a:rPr", E("a:solidFill", E("a:srgbClr", val=A)), E("a:latin", typeface="Cambria Math"), lang="en-US", sz=str(SIZE)))
def frac(n, d): return E("m:f", E("m:fPr", ctrl()), E("m:num", n), E("m:den", d))
def bar(e): return E("m:acc", E("m:accPr", E("m:chr", m_val="\u0305"), ctrl()), E("m:e", e))
def paren(*kids, beg="(", end=")"): return E("m:d", E("m:dPr", E("m:begChr", m_val=beg), E("m:endChr", m_val=end), ctrl()), E("m:e", list(kids)))
def limlow(e, lim): return E("m:limLow", E("m:e", e), E("m:lim", lim))


def nary(body, lo=None, hi=None, chr_="∑"):
    pr = E("m:naryPr", E("m:chr", m_val=chr_), E("m:limLoc", m_val="undOvr"))
    if lo is None: pr.append(E("m:subHide", m_val="1"))
    if hi is None: pr.append(E("m:supHide", m_val="1"))
    pr.append(ctrl())
    return E("m:nary", pr, E("m:sub", lo if lo is not None else []), E("m:sup", hi if hi is not None else []), E("m:e", body))


# ---------- common symbols ----------
def V(name, color, s=None, p=None, p_up=True):
    """Variable `name` (italic) with optional subscript s and superscript p (upright label by default)."""
    base = r(name, color)
    if s is None and p is None: return base
    S_ = s if not isinstance(s, str) else r(s, color)
    P_ = (up(p, color) if p_up else r(p, color)) if isinstance(p, str) else p
    if p is None: return sub(base, S_)
    if s is None: return sup(base, P_)
    return subsup(base, S_, P_)


def comma(): return up(", ")
def gap(): return up(" ")                       # em space
def op(o, color=A): return up(o, color)


# ---------- equations (same content and colors as figs/make_eqs.py, horizon T) ----------
def sumT(body): return nary(body, grp(r("t"), up("="), up("1")), grp(r("T", K)))


EQS = {}
EQS["objective_sim_s"] = grp(limlow(up("min"), bold("d")), up(" "),
                         sumT([paren(V("c", I, "t", "E"), V("P", A, "t", "fac"), up("Δ", K), r("t", K), op("+"),
                                     sup(r("c", K), up("W", K)), V("V", A, "t", "con"), op("+"), r("σ", K), V("V", A, "t", "con"))]))
EQS["decisions_s"] = grp(sub(bold("d", D), r("t", D)), op("="),
                         paren(sub(r("x", D), r("Bt", D)), comma(), sub(r("g", D), r("t", D)), comma(), sub(r("s", D), r("t", D)), comma(),
                               sub(r("z", D), r("t", D)), comma(), sub(r("a", D), r("t", D))))
lam = lambda idx: sub(r("λ", I), r(idx, I))
xj = lambda idx: sub(r("x", D), r(idx, D))
EQS["workload_s"] = grp(nary([lam("jτ")], grp(r("τ"), op("≤"), r("t"), op("−"), sub(r("D", K), r("j", K)))), op("≤"),
                        nary([xj("jτ")], grp(r("τ"), op("≤"), r("t"))), op("≤"),
                        nary([lam("jτ")], grp(r("τ"), op("≤"), r("t"))), comma(), gap(),
                        sub(r("x", D), r("Gt", D)), op("="), sub(r("g", D), r("t", D)), comma(), gap(),
                        txt("all work done by "), r("t"), op("="), r("T", K))
EQS["capacity_s"] = grp(V("u", A, "t", "CPU"), op("≤"), bar(r("u", K)), comma(), gap(),
                        V("P", A, "t", "fac"), op("≤"), bar(r("P", K)), comma(), gap(),
                        sub(r("s", D), r("t", D)), V("Q", A, "t", "cool"), op("≤"), sup(bar(r("Q", K)), up("wet", K)), comma(), gap(),
                        paren(up("1"), op("−"), sub(r("s", D), r("t", D))), V("Q", A, "t", "cool"), op("≤"), sup(bar(r("Q", K)), up("dry", K)),
                        comma(), gap(), V("Q", A, "t", "rej"), op("≤"), sup(bar(r("Q", K)), up("rej", K)))
EQS["physics_s"] = grp(paren(V("P", A, "t", "fac"), comma(), V("Q", A, "t", "cool"), comma(), V("Q", A, "t", "rej"), comma(), V("V", A, "t", "con")),
                       op("="), sub(r("ℳ", F), r("m", F)),
                       paren(sub(bold("d", D), r("t", D)), up("; "), V("u", I, "t", "web"), comma(), V("u", I, "t", "inf"), comma(), sub(r("ω", I), r("t", I))))
EQS["watercap_s"] = grp(nary([V("V", A, "t", "con")], grp(r("t"))), op("≤"), bar(r("V", K)))
EQS["domains_s"] = grp(xj("Bt"), op("∈"), up("{0, 0.005, …}"), comma(), gap(), sub(r("g", D), r("t", D)), op("∈"), up("{0, 1}"), comma(), gap(),
                       sub(r("s", D), r("t", D)), op("∈"), up("{0, 0.1, …, 1}"), comma(), gap(), sub(r("z", D), r("t", D)), op("∈"),
                       sub(r("𝒵"), r("m")), comma(), gap(), sub(r("a", D), r("t", D)), op("∈"), sub(r("𝒜"), r("m")), paren(sub(r("z", D), r("t", D))))
J = lambda w: grp(sub(r("J"), r("R")), paren(subsup(bold("d"), r(w), up("*"))))
EQS["regret_s"] = grp(sub(up("Regret"), r("m")), op("="), up("100"), frac(grp(*J("m"), op("−"), *J("R")), grp(*J("R"))))
EQS["rel_P"] = grp(V("P", A, "t", "IT"), op("="), r("P"), paren(sub(r("u"), r("t")), comma(), sub(r("g", D), r("t", D)), comma(), V("u", I, "t", "inf")))
EQS["rel_C"] = grp(paren(V("P", A, "t", "cool"), comma(), V("Q", A, "t", "rej")), op("="), r("C"),
                   paren(V("Q", A, "t", "cool"), comma(), sub(r("ω", I), r("t", I)), comma(), sub(r("z", D), r("t", D)), comma(), sub(r("a", D), r("t", D))))
EQS["rel_W"] = grp(V("V", A, "t", "con"), op("="), r("W"), paren(V("Q", A, "t", "rej"), comma(), sub(r("ω", I), r("t", I))))
pu = lambda: grp(r("p"), paren(r("u")), op("="))
EQS["P1"] = grp(*pu(), r("α", F), op("+"), r("β", F), r("u"))
EQS["P2"] = grp(*pu(), r("α", F), op("+"), r("β", F), r("u"), op("+"), r("κ", F), sup(r("u"), up("2")))
um = paren(r("u"), op("−"), up("0.1"))
EQS["P3"] = grp(*pu(), r("α", F), op("+"), sub(r("β", F), up("0", F)), up("min"), paren(r("u"), comma(), up("0.1")), op("+"),
                sub(r("β", F), up("1", F)), sub(paren(r("u"), op("−"), up("0.1")), up("+")), op("+"),
                r("κ", F), subsup(paren(r("u"), op("−"), up("0.1")), up("+"), up("2")))
EQS["C1"] = grp(sup(r("P"), up("comp")), op("="), sup(r("Q"), up("ch")), op("/"), up("COP", K))
EQS["C2"] = grp(up("1/COP"), op("="), r("k", K), paren(up("max"), paren(sup(r("T", I), up("wb", I)), comma(), up("14")), op("+"), up("1"), beg="[", end="]"),
                comma(), gap(), r("ϕ"), op("="), r("z", D), up(" clip"),
                paren(paren(up("12.5"), op("−"), sup(r("T", I), up("wb", I))), op("/"), up("6"), comma(), up("0"), comma(), up("1")))
EQS["W1"] = grp(r("W"), op("="), r("A", F), op("+"), r("B", F), sup(r("Q"), up("rej")))
EQS["W2"] = grp(r("W"), op("="), r("A", F), paren(r("ω", I)), op("+"), r("B", F), sup(r("Q"), up("rej")))
EQS["W3"] = grp(r("W"), op("="), r("A", F), paren(r("ω", I)), op("+"), r("B", F), paren(r("ω", I)), sup(r("Q"), up("rej")))
def dot(e): return E("m:acc", E("m:accPr", E("m:chr", m_val="\u0307"), ctrl()), E("m:e", e))
EQS["balances"] = grp(dot(r("Q")), op("="), r("ρ"), dot(r("V")), sub(r("c"), r("p")), up("Δ"), r("T"), comma(), gap(),
                      V("V", A, None, "wd"), op("="), V("V", A, None, "con"), op("+"), V("V", A, None, "dis"))
gt = lambda s: sub(r("g", D), r(s, D))
rt = lambda: sub(r("r", D), r("t", D))
EQS["ext_r1"] = grp(rt(), op("∈"), up("{0, 1}", D), comma(), gap(), rt(), op("≥"), gt("t"), op("−"), gt("t−1"), comma(), gap(),
                    rt(), op("≤"), gt("t"), comma(), gap(), rt(), op("≤"), up("1", D), op("−"), gt("t−1"))
EQS["ext_r2"] = grp(up("0"), op("≤"), xj("Gt"), op("≤"), gt("t"), op("−"), r("δ", K), sub(r("r", D), r("t", D)), comma(), gap(),
                    nary([sub(r("r", D), r("t", D))], grp(r("t"), op("∈"), up("day"))), op("≤"), r("R", K))
b0 = lambda s: subsup(r("b", I), r(s, I), up("0", I))
EQS["ext_c1"] = grp(nary([b0("js")], grp(r("s"), op("≤"), r("t"))), op("+"), nary([lam("jτ")], grp(r("τ"), op("≤"), r("t"), op("−"), sub(r("D", K), r("j", K)))),
                    op("≤"), nary([xj("jτ")], grp(r("τ"), op("≤"), r("t"))), op("≤"),
                    nary([b0("js")], grp(r("s"))), op("+"), nary([lam("jτ")], grp(r("τ"), op("≤"), r("t"))), comma(), gap(),
                    r("t"), op("="), up("1, …, "), r("H", K))
EQS["ext_c2"] = grp(r("H", K), op("=", K), r("T", K), op("+", K), limlow(up("max", K), r("j", K)), sub(r("D", K), r("j", K)))


def math_shape(slide, name, x, y, w, h, fallback_png):
    """Insert equation `name` as an editable PowerPoint equation with a picture fallback; returns nothing."""
    tree = slide.shapes._spTree
    ids = [int(e.get("id")) for e in tree.iter(q("p:cNvPr")) if e.get("id", "").isdigit()]
    sid = str(max(ids + [1]) + 1)
    _, rid = slide.part.get_or_add_image_part(str(fallback_png))
    xfrm = lambda: E("a:xfrm", E("a:off", x=str(int(Inches(x))), y=str(int(Inches(y)))),
                     E("a:ext", cx=str(int(Inches(w))), cy=str(int(Inches(h)))))
    geom = lambda: E("a:prstGeom", E("a:avLst"), prst="rect")
    para = E("a:p", E("a14:m", E("m:oMathPara", E("m:oMathParaPr", E("m:jc", m_val="left")), E("m:oMath", copy.deepcopy(EQS[name])))),
             E("a:endParaRPr", lang="en-US", sz=str(SIZE)))
    choice_sp = E("p:sp",
                  E("p:nvSpPr", E("p:cNvPr", id=sid, name=f"Equation {name}"), E("p:cNvSpPr", txBox="1"), E("p:nvPr")),
                  E("p:spPr", xfrm(), geom(), E("a:noFill")),
                  E("p:txBody", E("a:bodyPr", E("a:noAutofit"), wrap="none", lIns="0", tIns="0", rIns="0", bIns="0", anchor="ctr"),
                    E("a:lstStyle"), para))
    locks = E("a:spLocks", noRot="1", noChangeAspect="1", noMove="1", noResize="1", noEditPoints="1",
              noAdjustHandles="1", noChangeArrowheads="1", noChangeShapeType="1", noTextEdit="1")
    blip = E("a:blipFill", E("a:blip"), E("a:stretch", E("a:fillRect")))
    blip[0].set(q("r:embed"), rid)
    fb_run = E("a:r", E("a:rPr", E("a:noFill"), lang="en-US"), E("a:t")); fb_run[-1].text = " "
    fallback_sp = E("p:sp",
                    E("p:nvSpPr", E("p:cNvPr", id=sid, name=f"Equation {name}"), E("p:cNvSpPr", locks, txBox="1"), E("p:nvPr")),
                    E("p:spPr", xfrm(), geom(), blip),
                    E("p:txBody", E("a:bodyPr"), E("a:lstStyle"), E("a:p", fb_run)))
    choice = E("mc:Choice", choice_sp, Requires="a14")
    ac = E("mc:AlternateContent", choice, E("mc:Fallback", fallback_sp))
    tree.append(ac)

# ---------- node labels for the zoom-in slides ----------
EQS["n_lam"] = grp(sub(r("λ", I), r("jt", I)))
EQS["n_x"] = grp(sub(r("x", D), r("Bt", D)))
EQS["n_g"] = grp(sub(r("g", D), r("t", D)))
EQS["n_uweb"] = grp(V("u", I, "t", "web"))
EQS["n_u"] = grp(sub(r("u"), r("t")), op("="), V("u", I, "t", "web"), op("+"), sub(r("x", D), r("Bt", D)))
EQS["n_PIT"] = grp(V("P", A, "t", "IT"))
EQS["n_QIT"] = grp(V("Q", A, "t", "IT"), op("≈"), V("P", A, "t", "IT"))
EQS["n_Qcool"] = grp(V("Q", A, "t", "cool"))
EQS["n_omega"] = grp(sub(r("ω", I), r("t", I)))
EQS["n_s"] = grp(sub(r("s", D), r("t", D)))
EQS["n_z"] = grp(sub(r("z", D), r("t", D)))
EQS["n_a"] = grp(sub(r("a", D), r("t", D)))
EQS["n_Pcool"] = grp(V("P", A, "t", "cool"))
EQS["n_Qrej"] = grp(V("Q", A, "t", "rej"))
EQS["n_Pfac"] = grp(V("P", A, "t", "fac"), op("="), V("P", A, "t", "IT"), op("+"), V("P", A, "t", "cool"), op("+"), V("P", A, "t", "other"))
EQS["n_Vcon"] = grp(V("V", A, "t", "con"))
EQS["n_Vwd"] = grp(V("V", A, "t", "wd"), op("="), frac(up("COC", K), grp(up("COC", K), op("−"), up("1"))), V("V", A, "t", "con"))
EQS["n_lamB"] = grp(sub(r("λ", I), r("Bt", I)))
EQS["n_lamG"] = grp(sub(r("λ", I), r("Gt", I)))
EQS["n_uinf"] = grp(V("u", I, "t", "inf"))

# ---------- zoom-in v2 labels ----------
EQS["n_xG"] = grp(sub(r("x", D), r("Gt", D)), op("=", D), sub(r("g", D), r("t", D)))
EQS["n_uCPU"] = grp(V("u", A, "t", "CPU"))
EQS["n_utr"] = grp(V("u", A, "t", "tr"))
def _pool(lbl, u):
    return grp(V("P", A, "t", lbl), op("="), nary([sub(r("N", K), r("h", K)), sub(r("P", F), r("h", F)), paren(u)], grp(r("h"), op("∈"), up(lbl))))
EQS["n_PCPU"] = _pool("CPU", V("u", A, "t", "CPU"))
EQS["n_Ptr"] = _pool("tr", V("u", A, "t", "tr"))
EQS["n_Pinf"] = _pool("inf", V("u", I, "t", "inf"))
EQS["n_PIT2"] = grp(V("P", A, "t", "IT"), op("="), paren(up("1"), op("+"), sub(r("f", K), up("net", K))), nary([subsup(r("P"), r("t"), r("k"))], grp(r("k"), op("∈"), up("{CPU, tr, inf}"))))
EQS["n_QIT2"] = grp(V("Q", A, "t", "IT"), op("="), paren(up("1"), op("+"), r("ℓ", K)), V("P", A, "t", "IT"))
EQS["n_split"] = grp(V("Q", A, "t", "wet"), op("="), sub(r("s", D), r("t", D)), V("Q", A, "t", "cool"))
EQS["n_split2"] = grp(V("Q", A, "t", "dry"), op("="), paren(up("1"), op("−"), sub(r("s", D), r("t", D))), V("Q", A, "t", "cool"))
EQS["c_w1"] = grp(txt("free-cooling share "), sub(r("ϕ"), r("t")), op("="), r("ϕ"), paren(sub(r("z", D), r("t", D)), comma(), V("T", I, "t", "wb")))
EQS["c_w2"] = grp(txt("chiller "), V("P", A, "t", "ch"), op("="), V("Q", A, "t", "ch"), op("/"), up("COP", K), txt("   (rated COP ≈ 6.1)"))
EQS["c_w3"] = grp(txt("tower fan and pumps, approach "), sub(r("a", D), r("t", D)))
EQS["c_d1"] = grp(txt("dry free-cooling coil when "), V("T", I, "t", "db"), txt(" is low"))
EQS["c_d2"] = grp(txt("air-cooled chiller   (rated COP ≈ 2.9)"))
EQS["n_Vdis"] = grp(V("V", A, "t", "dis"), op("="), frac(V("V", A, "t", "con"), grp(up("COC", K), op("−"), up("1"))))
EQS["rel_W2"] = grp(V("V", A, "t", "con"), op("="), r("W"), paren(V("Q", A, "t", "rej"), comma(), sub(r("ω", I), r("t", I)), comma(), sub(r("a", D), r("t", D))))
EQS["n_Pfacv"] = grp(V("P", A, "t", "fac"))
EQS["c_fc"] = grp(sub(r("ϕ"), r("t")), op("="), r("ϕ"), paren(sub(r("z", D), r("t", D)), comma(), V("T", I, "t", "wb")))
EQS["c_ch"] = grp(V("P", A, "t", "ch"), op("="), V("Q", A, "t", "ch"), op("/"), sub(up("COP"), r("t")))
EQS["n_Tdb"] = grp(V("T", I, "t", "db"))
EQS["n_PIT3"] = grp(V("P", A, "t", "IT"), op("="), nary([subsup(r("P"), r("t"), r("k"))], grp(r("k"), op("∈"), up("{CPU, tr, inf}"))))
EQS["n_QIT3"] = grp(V("Q", A, "t", "IT"), op("≈"), V("P", A, "t", "IT"))

EQS["objective_s"] = grp(limlow(up("min"), bold("d")), up(" "),
                         sumT([paren(V("c", I, "t", "E"), V("P", A, "t", "fac"), up("Δ", K), r("t", K), op("+"),
                                     sup(r("c", K), up("W", K)), V("V", A, "t", "con"))]), op("+"), r("Ψ"), paren(sup(bold("V"), up("con")), comma(), sup(bold("V"), up("wd")), comma(), sup(bold("V"), up("up")), comma(), sup(r("P"), up("peak"))))
EQS["n_PIT4"] = grp(V("P", A, "t", "IT"), op("≈"), V("P", A, "t", "CPU"), op("+"), V("P", A, "t", "tr"), op("+"), V("P", A, "t", "inf"))
EQS["n_Qcool3"] = grp(V("Q", A, "t", "cool"), op("≈"), V("Q", A, "t", "IT"), op("+"), V("P", A, "t", "hall"))
EQS["n_sQ"] = grp(sub(r("s", D), r("t", D)), V("Q", A, "t", "cool"))
EQS["n_1sQ"] = grp(paren(up("1"), op("−"), sub(r("s", D), r("t", D))), V("Q", A, "t", "cool"))
EQS["n_Pcool2"] = grp(V("P", A, "t", "cool"), op("="), V("P", A, "t", "hall"), op("+"), V("P", A, "t", "ch"), op("+"), V("P", A, "t", "pump"), op("+"), V("P", A, "t", "fan"))
EQS["n_QITv"] = grp(V("Q", A, "t", "IT"))

COPm = lambda *args: grp(sub(up("COP", F), r("m", F)), paren(*args))
EQS["c_fc2"] = grp(sub(r("ϕ"), r("t")), op("="), sub(r("ϕ", F), r("m", F)), paren(sub(r("z", D), r("t", D)), comma(), V("T", I, "t", "wb")))
EQS["c_chw"] = grp(V("P", A, "t", "ch"), op("="), V("Q", A, "t", "ch"), op("/"), *COPm(V("T", A, "t", "cd"), comma(), sub(up("PLR"), r("t"))))
EQS["c_chd"] = grp(V("P", A, "t", "ch"), op("="), V("Q", A, "t", "ch"), op("/"), *COPm(V("T", I, "t", "db"), comma(), sub(up("PLR"), r("t"))))
EQS["n_Qair"] = grp(V("Q", A, "t", "air"))
EQS["rel_W3"] = grp(V("V", A, "t", "con"), op("="), sub(r("W", F), r("m", F)), paren(V("Q", A, "t", "rej"), comma(), sub(r("ω", I), r("t", I)), comma(), sub(r("a", D), r("t", D))))
EQS["n_Vup"] = grp(V("V", A, "t", "up"))
EQS["n_Vup2"] = grp(V("V", A, "t", "up"), op("="), sup(r("e", K), up("up", K)), V("P", A, "t", "fac"), up("Δ", K), r("t", K))
EQS["n_Vwdv"] = grp(V("V", A, "t", "wd"))
om = lambda: sub(r("ω", I), r("t", I))
EQS["c_fc3"] = grp(sub(r("ϕ"), r("t")), op("="), sub(r("ϕ", F), r("m", F)), paren(sub(r("z", D), r("t", D)), comma(), om(), comma(), sub(r("a", D), r("t", D))))
EQS["c_fcd"] = grp(sub(r("ϕ"), r("t")), op("="), sub(r("ϕ", F), r("m", F)), paren(V("T", I, "t", "db")))
EQS["c_ldw"] = grp(V("Q", A, "t", "ch"), op("="), paren(up("1"), op("−"), sub(r("ϕ"), r("t"))), sub(r("s", D), r("t", D)), V("Q", A, "t", "cool"))
EQS["c_ldd"] = grp(V("Q", A, "t", "ch"), op("="), paren(up("1"), op("−"), sub(r("ϕ"), r("t"))), paren(up("1"), op("−"), sub(r("s", D), r("t", D))), V("Q", A, "t", "cool"))
EQS["c_chw3"] = grp(V("P", A, "t", "ch"), op("="), V("Q", A, "t", "ch"), op("/"), *COPm(om(), comma(), sub(r("a", D), r("t", D)), comma(), V("Q", A, "t", "ch")))
EQS["c_chd3"] = grp(V("P", A, "t", "ch"), op("="), V("Q", A, "t", "ch"), op("/"), *COPm(V("T", I, "t", "db"), comma(), V("Q", A, "t", "ch")))
EQS["n_Vup3"] = grp(V("V", A, "t", "up"), op("="), nary([sub(r("e", K), r("k", K)), V("g", I, "kt"), V("P", A, "t", "fac"), up("Δ", K), r("t", K)], grp(r("k"))))
EQS["n_omdef"] = grp(om(), op("="), paren(V("T", I, "t", "wb"), comma(), V("T", I, "t", "db")))
sumH = lambda body: nary(body, grp(r("t"), up("="), up("1")), grp(r("H", K)))
EQS["objective_H"] = grp(limlow(up("min"), bold("d")), up(" "),
                         sumH([paren(V("c", I, "t", "E"), V("P", A, "t", "fac"), up("Δ", K), r("t", K), op("+"),
                                     sup(r("c", K), up("W", K)), V("V", A, "t", "con"))]), op("+"), r("Ψ"),
                         paren(sup(bold("V"), up("con")), comma(), sup(bold("V"), up("wd")), comma(), sup(bold("V"), up("up")), comma(), sup(r("P"), up("peak"))))
EQS["decisions_H"] = grp(sub(bold("d", D), r("t", D)), op("="),
                         paren(sub(r("x", D), r("Bt", D)), comma(), sub(r("g", D), r("t", D)), comma(), sub(r("r", D), r("t", D)), comma(),
                               sub(r("s", D), r("t", D)), comma(), sub(r("z", D), r("t", D)), comma(), sub(r("a", D), r("t", D))))
EQS["wk_restart"] = grp(xj("Gt"), op("≤"), gt("t"), op("−"), r("δ", K), rt(), comma(), gap(), rt(), op("≥"), gt("t"), op("−"), gt("t−1"))
EQS["n_dm"] = grp(subsup(bold("d"), r("m"), up("*")))
EQS["n_dR"] = grp(subsup(bold("d"), r("R"), up("*")))
EQS["n_JR"] = grp(sub(r("J"), r("R")), paren(up("·")))
