"""Equation images for the deck: one renderer, one font (Computer Modern), fixed scale, color by role.
Colors (project notation): decision green, hourly input blue, constant red, fitted purple, computed black.
Size classes: "m" (main, ~19 pt on slide) and "s" (tables/backups, ~16 pt). Placed at one fixed scale by build_v5.py.
Run:  python figs/make_eqs.py"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent / "eq"; OUT.mkdir(exist_ok=True)
plt.rcParams.update({"mathtext.fontset": "cm"})
D, I, K, F, A = "#2e7d32", "#1f5fa8", "#b23a2e", "#7b3f9e", "#111111"   # decision, input, constant, fitted, computed
SIZE = {"m": 24, "s": 20}                                                 # pt at render; scaled identically on slides


def eq(name, parts, cls="m"):
    fig = plt.figure(figsize=(30, 1.8), dpi=200)
    r = fig.canvas.get_renderer(); x = 0.005
    for tex, col in parts:
        t = fig.text(x, 0.4, f"${tex}$", color=col, fontsize=SIZE[cls], va="baseline")
        x += t.get_window_extent(r).width / fig.bbox.width + 0.0003
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.03, facecolor="white")
    plt.close(fig)


R = lambda w: r"\mathrm{%s}" % w
PLUS, MINUS = (r"\,+\,", A), (r"\,-\,", A)

for cls in ("m", "s"):
    sfx = "" if cls == "m" else "_s"
    eq("objective_sim" + sfx, [(r"\min_{\mathbf{d}}\ \sum_{t=1}^{T}(", A), (r"c^{\mathrm{E}}_t", I), (r"\,P^{\mathrm{fac}}_t\,", A),
                           (r"\Delta t", K), PLUS, (r"c^{\mathrm{W}}", K), (r"\,V^{\mathrm{con}}_t", A), PLUS, (r"\sigma", K), (r"\,V^{\mathrm{con}}_t", A), (r")", A)], cls)
    eq("decisions" + sfx, [(r"\mathbf{d}_t=(x_{Bt},\,g_t,\,s_t,\,z_t,\,a_t)", D)], cls)
    eq("workload1" + sfx, [(r"\sum_{\tau\leq t-D_j}\lambda_{j\tau}", I), (r"\ \leq\ ", A), (r"\sum_{\tau\leq t} x_{j\tau}", D),
                           (r"\ \leq\ ", A), (r"\sum_{\tau\leq t}\lambda_{j\tau}", I), (r",\quad t=1,\dots,", A), (r"T", K)], cls)
    eq("workload2" + sfx, [(r"\sum_{t=1}^{T} x_{jt}", D), (r"=", A), (r"\sum_{t=1}^{T}\lambda_{jt}", I), (r",\qquad", A),
                           (r"x_{Gt}=g_t", D), (r",\qquad j\in\{B,G\}", A)], cls)
    eq("capacity" + sfx, [(r"u^{\mathrm{CPU}}_t\leq", A), (r"\bar u", K), (r",\quad P^{\mathrm{fac}}_t\leq", A),
                          (r"\bar P", K), (r",\quad", A), (r"s_t", D), (r"\,Q^{\mathrm{cool}}_t\leq", A), (r"\bar Q^{\mathrm{wet}}", K),
                          (r",\quad(1-", A), (r"s_t", D), (r")\,Q^{\mathrm{cool}}_t\leq", A), (r"\bar Q^{\mathrm{dry}}", K),
                          (r",\quad Q^{\mathrm{rej}}_t\leq", A), (r"\bar Q^{\mathrm{rej}}", K)], cls)
    eq("physics" + sfx, [(r"(P^{\mathrm{fac}}_t,\,Q^{\mathrm{cool}}_t,\,Q^{\mathrm{rej}}_t,\,V^{\mathrm{con}}_t)=", A), (r"\mathcal{M}_m", F), (r"(", A),
                         (r"\mathbf{d}_t", D), (r";\ ", A), (r"u^{\mathrm{web}}_t,\,u^{\mathrm{inf}}_t,\,\omega_t", I), (r")", A)], cls)
    eq("watercap" + sfx, [(r"\sum_{t=1}^{T} V^{\mathrm{con}}_t\ \leq\ ", A), (r"\bar V", K)], cls)
    eq("domains" + sfx, [(r"x_{Bt}", D), (r"\in\{0,0.005,\dots\},\quad", A), (r"g_t", D), (r"\in\{0,1\},\quad", A), (r"s_t", D),
                         (r"\in\{0,0.1,\dots,1\},\quad", A), (r"z_t", D), (r"\in\mathcal{Z}_m,\quad", A), (r"a_t", D),
                         (r"\in\mathcal{A}_m(", A), (r"z_t", D), (r")", A)], cls)
    eq("regret" + sfx, [(r"\mathrm{Regret}_m=100\,\frac{J_R(\mathbf{d}^*_m)-J_R(\mathbf{d}^*_R)}{J_R(\mathbf{d}^*_R)}", A)], cls)

eq("legend", [(R("decision"), D), (r"\quad", A), (R("input"), I), (r"\quad", A), (R("constant"), K), (r"\quad", A), (R("computed"), A)], "s")
eq("legend_fit", [(R("decision"), D), (r"\quad", A), (R("input"), I), (r"\quad", A), (R("constant"), K), (r"\quad", A),
                  (R("fitted"), F), (r"\quad", A), (R("computed"), A)], "s")

# slide 6: the three mappings
eq("rel_P", [(r"P^{\mathrm{IT}}_t=P(u_t,", A), (r"g_t", D), (r",", A), (r"u^{\mathrm{inf}}_t", I), (r")", A)], "s")
eq("rel_C", [(r"(P^{\mathrm{cool}}_t,Q^{\mathrm{rej}}_t)=C(Q^{\mathrm{cool}}_t,", A), (r"\omega_t", I), (",", A), (r"z_t,a_t", D), (")", A)], "s")
eq("rel_W", [(r"V^{\mathrm{con}}_t=W(Q^{\mathrm{rej}}_t,", A), (r"\omega_t", I), (r")", A)], "s")

# backup: model table forms
eq("P1", [(r"p(u)=", A), (r"\alpha", F), PLUS, (r"\beta", F), (r"u", A)], "s")
eq("P2", [(r"p(u)=", A), (r"\alpha", F), PLUS, (r"\beta", F), (r"u", A), PLUS, (r"\kappa", F), (r"u^2", A)], "s")
eq("P3", [(r"p(u)=", A), (r"\alpha", F), PLUS, (r"\beta_0", F), (r"\min(u,0.1)", A), PLUS, (r"\beta_1", F), (r"(u-0.1)_+", A), PLUS,
          (r"\kappa", F), (r"(u-0.1)_+^2", A)], "s")
eq("C1", [(r"P^{\mathrm{comp}}=Q^{\mathrm{ch}}/", A), (r"\mathrm{COP}", K)], "s")
eq("C2", [(r"1/\mathrm{COP}=", A), (r"k", K), (r"[\max(", A), (r"T^{\mathrm{wb}}", I), (r",14)+1],\quad\phi=", A), (r"z", D),
          (r"\,\mathrm{clip}((12.5-", A), (r"T^{\mathrm{wb}}", I), (r")/6,\,0,\,1)", A)], "s")
eq("W1", [(r"W=", A), (r"A", F), PLUS, (r"B", F), (r"\,Q^{\mathrm{rej}}", A)], "s")
eq("W2", [(r"W=", A), (r"A(", F), (r"\omega", I), (r")", F), PLUS, (r"B", F), (r"\,Q^{\mathrm{rej}}", A)], "s")
eq("W3", [(r"W=", A), (r"A(", F), (r"\omega", I), (r")", F), PLUS, (r"B(", F), (r"\omega", I), (r")", F), (r"\,Q^{\mathrm{rej}}", A)], "s")
eq("balances", [(r"\dot Q=\rho\dot V c_p\Delta T,\qquad V^{\mathrm{wd}}=V^{\mathrm{con}}+V^{\mathrm{dis}}", A)], "s")

# backup: planned extensions
eq("ext_r1", [(r"r_t\in\{0,1\},\quad r_t\geq g_t-g_{t-1},\quad r_t\leq g_t,\quad r_t\leq 1-g_{t-1}", D)], "s")
eq("ext_r2", [(r"0\leq x_{Gt}\leq g_t", D), MINUS, (r"\delta", K), (r"\,r_t", D), (r",\qquad\sum_{t\in\mathrm{day}}", A), (r"r_t", D),
              (r"\leq", A), (r"R", K)], "s")
eq("ext_c1", [(r"\sum_{s\leq t}b^0_{js}+\sum_{\tau\leq t-D_j}\lambda_{j\tau}", I), (r"\ \leq\ ", A), (r"\sum_{\tau\leq t}x_{j\tau}", D),
              (r"\ \leq\ ", A), (r"\sum_{s}b^0_{js}+\sum_{\tau\leq t}\lambda_{j\tau}", I), (r",\quad t=1,\dots,", A), (r"H", K)], "s")
eq("ext_c2", [(r"H=T+\max_j D_j", K)], "s")
print("equations written to", OUT)
# single-line workload and compact cap (used on slides)
eq("workload_s", [(r"\sum_{\tau\leq t-D_j}\lambda_{j\tau}", I), (r"\ \leq\ ", A), (r"\sum_{\tau\leq t} x_{j\tau}", D),
                  (r"\ \leq\ ", A), (r"\sum_{\tau\leq t}\lambda_{j\tau}", I), (r",\quad", A), (r"x_{Gt}=g_t", D),
                  (r",\quad \mathrm{all\ work\ done\ by}\ t=", A), (r"T", K)], "s")
eq("watercap_s", [(r"\sum_{t} V^{\mathrm{con}}_t\ \leq\ ", A), (r"\bar V", K)], "s")
# node labels for the zoom-in slides
S_ = "s"
eq("n_lam", [(r"\lambda_{jt}", I)], S_); eq("n_x", [(r"x_{Bt}", D)], S_); eq("n_g", [(r"g_t", D)], S_)
eq("n_uweb", [(r"u^{\mathrm{web}}_t", I)], S_)
eq("n_u", [(r"u_t=", A), (r"u^{\mathrm{web}}_t", I), (r"\,+\,", A), (r"x_{Bt}", D)], S_)
eq("n_PIT", [(r"P^{\mathrm{IT}}_t", A)], S_); eq("n_QIT", [(r"Q^{\mathrm{IT}}_t\approx P^{\mathrm{IT}}_t", A)], S_)
eq("n_Qcool", [(r"Q^{\mathrm{cool}}_t", A)], S_); eq("n_omega", [(r"\omega_t", I)], S_)
eq("n_s", [(r"s_t", D)], S_); eq("n_z", [(r"z_t", D)], S_); eq("n_a", [(r"a_t", D)], S_)
eq("n_Pcool", [(r"P^{\mathrm{cool}}_t", A)], S_); eq("n_Qrej", [(r"Q^{\mathrm{rej}}_t", A)], S_)
eq("n_Pfac", [(r"P^{\mathrm{fac}}_t=P^{\mathrm{IT}}_t+P^{\mathrm{cool}}_t+P^{\mathrm{other}}_t", A)], S_)
eq("n_Vcon", [(r"V^{\mathrm{con}}_t", A)], S_)
eq("n_Vwd", [(r"V^{\mathrm{wd}}_t=", A), (r"\frac{\mathrm{COC}}{\mathrm{COC}-1}", K), (r"\,V^{\mathrm{con}}_t", A)], S_)
eq("n_lamB", [(r"\lambda_{Bt}", I)], "s"); eq("n_lamG", [(r"\lambda_{Gt}", I)], "s"); eq("n_uinf", [(r"u^{\mathrm{inf}}_t", I)], "s")
# zoom-in v2 labels
eq("n_xG", [(r"x_{Gt}=g_t", D)], "s"); eq("n_uCPU", [(r"u^{\mathrm{CPU}}_t", A)], "s"); eq("n_utr", [(r"u^{\mathrm{tr}}_t", A)], "s")
for lbl, u, uc in (("CPU", r"u^{\mathrm{CPU}}_t", A), ("tr", r"u^{\mathrm{tr}}_t", A), ("inf", r"u^{\mathrm{inf}}_t", I)):
    eq({"CPU": "n_PCPU", "tr": "n_Ptr", "inf": "n_Pinf"}[lbl],
       [(r"P^{\mathrm{%s}}_t=\sum_{h\in\mathrm{%s}}" % (lbl, lbl), A), (r"N_h", K), (r"P_h", F), (r"(", A), (u, uc), (r")", A)], "s")
eq("n_PIT2", [(r"P^{\mathrm{IT}}_t=(1+", A), (r"f_{\mathrm{net}}", K), (r")\sum_{k\in\{\mathrm{CPU,tr,inf}\}}P^k_t", A)], "s")
eq("n_QIT2", [(r"Q^{\mathrm{IT}}_t=(1+", A), (r"\ell", K), (r")\,P^{\mathrm{IT}}_t", A)], "s")
eq("n_split", [(r"Q^{\mathrm{wet}}_t=", A), (r"s_t", D), (r"\,Q^{\mathrm{cool}}_t", A)], "s")
eq("n_split2", [(r"Q^{\mathrm{dry}}_t=(1-", A), (r"s_t", D), (r")\,Q^{\mathrm{cool}}_t", A)], "s")
eq("c_w1", [(r"\mathrm{free\ cooling\ share}\ \phi_t=\phi(", A), (r"z_t", D), (r",", A), (r"T^{\mathrm{wb}}_t", I), (r")", A)], "s")
eq("c_w2", [(r"\mathrm{chiller}\ P^{\mathrm{ch}}_t=Q^{\mathrm{ch}}_t/", A), (r"\mathrm{COP}", K), (r"\quad(\mathrm{rated\ COP}\approx 6.1)", A)], "s")
eq("c_w3", [(r"\mathrm{tower\ fan\ and\ pumps,\ approach}\ ", A), (r"a_t", D)], "s")
eq("c_d1", [(r"\mathrm{dry\ free\ cooling\ coil\ when}\ ", A), (r"T^{\mathrm{db}}_t", I), (r"\ \mathrm{is\ low}", A)], "s")
eq("c_d2", [(r"\mathrm{air\ cooled\ chiller}\quad(\mathrm{rated\ COP}\approx 2.9)", A)], "s")
eq("n_Vdis", [(r"V^{\mathrm{dis}}_t=", A), (r"\frac{V^{\mathrm{con}}_t}{\mathrm{COC}-1}", A)], "s")
eq("rel_W2", [(r"V^{\mathrm{con}}_t=W(Q^{\mathrm{rej}}_t,", A), (r"\omega_t", I), (r",", A), (r"a_t", D), (r")", A)], "s")
eq("n_Pfacv", [(r"P^{\mathrm{fac}}_t", A)], "s")
eq("c_fc", [(r"\phi_t=\phi(", A), (r"z_t", D), (r",", A), (r"T^{\mathrm{wb}}_t", I), (r")", A)], "s")
eq("c_ch", [(r"P^{\mathrm{ch}}_t=Q^{\mathrm{ch}}_t/\mathrm{COP}_t", A)], "s")
eq("n_Tdb", [(r"T^{\mathrm{db}}_t", I)], "s")
eq("n_PIT3", [(r"P^{\mathrm{IT}}_t=\sum_{k\in\{\mathrm{CPU,tr,inf}\}}P^k_t", A)], "s")
eq("n_QIT3", [(r"Q^{\mathrm{IT}}_t\approx P^{\mathrm{IT}}_t", A)], "s")

for cls in ("m", "s"):
    eq("objective" + ("" if cls == "m" else "_s"), [(r"\min_{\mathbf{d}}\ \sum_{t=1}^{T}(", A), (r"c^{\mathrm{E}}_t", I), (r"\,P^{\mathrm{fac}}_t\,", A),
       (r"\Delta t", K), PLUS, (r"c^{\mathrm{W}}", K), (r"\,V^{\mathrm{con}}_t)\,+\,\Psi(\mathbf{V}^{\mathrm{con}},\mathbf{V}^{\mathrm{wd}},\mathbf{V}^{\mathrm{up}},P^{\mathrm{peak}})", A)], cls)
eq("n_PIT4", [(r"P^{\mathrm{IT}}_t\approx P^{\mathrm{CPU}}_t+P^{\mathrm{tr}}_t+P^{\mathrm{inf}}_t", A)], "s")
eq("n_Qcool3", [(r"Q^{\mathrm{cool}}_t\approx Q^{\mathrm{IT}}_t+P^{\mathrm{hall}}_t", A)], "s")
eq("n_sQ", [(r"s_t", D), (r"\,Q^{\mathrm{cool}}_t", A)], "s")
eq("n_1sQ", [(r"(1-", A), (r"s_t", D), (r")\,Q^{\mathrm{cool}}_t", A)], "s")
eq("n_Pcool2", [(r"P^{\mathrm{cool}}_t=P^{\mathrm{hall}}_t+P^{\mathrm{ch}}_t+P^{\mathrm{pump}}_t+P^{\mathrm{fan}}_t", A)], "s")
eq("n_QITv", [(r"Q^{\mathrm{IT}}_t", A)], "s")

eq("c_fc2", [(r"\phi_t=", A), (r"\phi_m", F), (r"(", A), (r"z_t", D), (r",", A), (r"T^{\mathrm{wb}}_t", I), (r")", A)], "s")
eq("c_chw", [(r"P^{\mathrm{ch}}_t=Q^{\mathrm{ch}}_t/", A), (r"\mathrm{COP}_m", F), (r"(T^{\mathrm{cd}}_t,\mathrm{PLR}_t)", A)], "s")
eq("c_chd", [(r"P^{\mathrm{ch}}_t=Q^{\mathrm{ch}}_t/", A), (r"\mathrm{COP}_m", F), (r"(", A), (r"T^{\mathrm{db}}_t", I), (r",\mathrm{PLR}_t)", A)], "s")
eq("n_Qair", [(r"Q^{\mathrm{air}}_t", A)], "s")
eq("rel_W3", [(r"V^{\mathrm{con}}_t=", A), (r"W_m", F), (r"(Q^{\mathrm{rej}}_t,", A), (r"\omega_t", I), (r",", A), (r"a_t", D), (r")", A)], "s")
eq("n_Vup", [(r"V^{\mathrm{up}}_t", A)], "s")
eq("n_Vup2", [(r"V^{\mathrm{up}}_t=", A), (r"e^{\mathrm{up}}", K), (r"\,P^{\mathrm{fac}}_t\,", A), (r"\Delta t", K)], "s")
eq("n_Vwdv", [(r"V^{\mathrm{wd}}_t", A)], "s")
eq("c_fc3", [(r"\phi_t=", A), (r"\phi_m", F), (r"(", A), (r"z_t", D), (r",", A), (r"\omega_t", I), (r",", A), (r"a_t", D), (r")", A)], "s")
eq("c_fcd", [(r"\phi_t=", A), (r"\phi_m", F), (r"(", A), (r"T^{\mathrm{db}}_t", I), (r")", A)], "s")
eq("c_ldw", [(r"Q^{\mathrm{ch}}_t=(1-\phi_t)\,", A), (r"s_t", D), (r"\,Q^{\mathrm{cool}}_t", A)], "s")
eq("c_ldd", [(r"Q^{\mathrm{ch}}_t=(1-\phi_t)(1-", A), (r"s_t", D), (r")\,Q^{\mathrm{cool}}_t", A)], "s")
eq("c_chw3", [(r"P^{\mathrm{ch}}_t=Q^{\mathrm{ch}}_t/", A), (r"\mathrm{COP}_m", F), (r"(", A), (r"\omega_t", I), (r",", A), (r"a_t", D), (r",Q^{\mathrm{ch}}_t)", A)], "s")
eq("c_chd3", [(r"P^{\mathrm{ch}}_t=Q^{\mathrm{ch}}_t/", A), (r"\mathrm{COP}_m", F), (r"(", A), (r"T^{\mathrm{db}}_t", I), (r",Q^{\mathrm{ch}}_t)", A)], "s")
eq("n_Vup3", [(r"V^{\mathrm{up}}_t=\sum_k", A), (r"e_k", K), (r"\,", A), (r"g_{kt}", I), (r"\,P^{\mathrm{fac}}_t\,", A), (r"\Delta t", K)], "s")
eq("n_omdef", [(r"\omega_t=(T^{\mathrm{wb}}_t,T^{\mathrm{db}}_t)", I)], "s")
eq("objective_H", [(r"\min_{\mathbf{d}}\ \sum_{t=1}^{H}(", A), (r"c^{\mathrm{E}}_t", I), (r"\,P^{\mathrm{fac}}_t\,", A),
       (r"\Delta t", K), PLUS, (r"c^{\mathrm{W}}", K), (r"\,V^{\mathrm{con}}_t)\,+\,\Psi(\mathbf{V}^{\mathrm{con}},\mathbf{V}^{\mathrm{wd}},\mathbf{V}^{\mathrm{up}},P^{\mathrm{peak}})", A)], "s")
eq("decisions_H", [(r"\mathbf{d}_t=(x_{Bt},\,g_t,\,r_t,\,s_t,\,z_t,\,a_t)", D)], "s")
eq("wk_restart", [(r"x_{Gt}\leq g_t-", D), (r"\delta", K), (r"\,r_t,\qquad r_t\geq g_t-g_{t-1}", D)], "s")
eq("n_dm", [(r"\mathbf{d}^{*}_{m}", A)], "s"); eq("n_dR", [(r"\mathbf{d}^{*}_{R}", A)], "s"); eq("n_JR", [(r"J_R(\cdot)", A)], "s")
