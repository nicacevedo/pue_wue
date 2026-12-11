# C and E model specifications, sensitivities and critical assessment
2026-12-11 — refinement of [COOLING_MODEL_REGISTER](COOLING_MODEL_REGISTER.md).
This appendix supersedes the earlier suggestion to vary economizer EIR independently at fixed capacity and fixed power. Capacity factors are selectable options INSIDE C and E, not additional model families. No canonical simulator changes, no new field validation, no claim that pending external models have been reproduced. Preserve the existing whole-plant C1–C3 identifiers; the C table here isolates the mechanical component.

## 1. Definitions and experimental protocol

All Q and P in kW thermal and electrical respectively, T in °C unless explicitly absolute K. Qc, Qe are actual useful heat removed; A=Qc,max and B=Qe,max are available single-machine/branch capacities, before load allocation; Qrated is the equipment rating at specified conditions. C=COPc=Qc/Pc, E=EIRe=Pe/Qe, both defined at positive duty only. Specify meter boundaries (air-cooled package includes condenser fans where documented; compressor-only ratings must not silently be treated as package ratings). Incremental economizer fans/pumps separately from common loop pumps. No double counting. C and E campaigns are independent; wet and dry calibrations separate.

s=CHWS, t=condenser inlet (DB for air-cooled; entering condenser water for wet), x=s-sref, y=t-tref, r=Qc/A; use available capacity, not nominal, unless source specifically uses nominal load. Let Tr=CHWR, b=DB, w=WB, Cw=m_w cp_w, Ca=m_a cp_a, M=min(Cw,Ca), D=Tr-b. Fixed active economizer fan speed, airflow and water flow at selected equipment design points; assume fixed P0 incremental active power only where justified. With fixed common water flow and known total loop duty L, Tr=s+L/Cw (not independent of s and L). If bypass or split flows, use actual branch inlet and branch flow. CHWS baseline 12 C; catalog comparison anchor 7 C/35 C/full load, not a universal reference rating. No universal airflow or UA assumed. Actual equipment domains and CRAH/server inlet limits required.

All derivatives below are local, holding the other independent inputs fixed, unless noted. Gradients ordered (s,t,r) for C; (Tr,b) for dry E. Temperature increments in K or °C give the same derivatives. At switching, clipping, interpolation knots, feasibility boundaries and staging changes use one-sided derivatives/active sets, not a fictitious smooth gradient. At fixed fan speed and flow there is no information to distinguish fan laws P~speed^1,^2,^3; retain variable-speed tests for later.

## 2. C models: explicit COP and capacity

Define p_d(z)=sum over nonnegative integer multi-indices i with |i|<=d of beta_i prod_j z_j^i_j. For z=(x,y,r), counts 4,10,20 for d=1,2,3. Explicit linear terms: 1,x,y,r; quadratic add x²,y²,r²,xy,xr,yr; cubic add x³,y³,r³,x²y,x²r,y²x,y²r,r²x,r²y,xyr. For two temperature inputs omit r and its terms (3,6,10 coefficients). Exact sensitivity for any monomial: partial_j p_d = sum_{i_j>=1} i_j beta_i z_j^(i_j-1) prod_{k!=j} z_k^i_k. Second derivatives use i_j(i_j-1) for repeated variable or i_j i_k for mixed derivatives. This supplies all polynomial terms and derivatives including C-Cubic and both capacity polynomial options, not merely the model names.

| C ID | COP equation | Partial derivatives at fixed r (temperature) / fixed temperatures (r) | Assessment |
|---|---|---|---|
| C1 | C0 | (0,0,0) | Useful control/baseline; not realistic over broad temperature ranges |
| C2 | eta U/(V-U), U=s+273.15-Ae, V=t+273.15+Ac (or native wet bridge/floor) | C_s=eta V/(V-U)^2; C_t=-eta U/(V-U)^2 times V_t; C_r=0 | Retain physics baseline; fixed approaches/efficiency miss controls and low ambient effects |
| C3 | K*r/(F(s,t)G(r)), K=C0 F_ref G(1), F=biquadratic, G=g0+g1 r+g2 r² | C_s=-C F_s/F; C_t=-C F_t/F; C_r=K(G-rG')/(F G²)=K(g0-g2 r²)/(F G²) | Retain; calibrated separability, not universal; low-load/staging/domain rules below |
| C4 component | [A_map(s,t)/P_full,map(s,t)] * H(r), H=r G(1)/G(r) | C_j=C(A_map,j/A_map-P_full,map,j/P_full,map) for j=s,t; C_r=C_full G(1)(G-rG')/G² | Full-load map promising; PLR borrowed until measured, not whole-system C4 |
| C-Lin | p1(x,y,r) | (beta_x,beta_y,beta_r) | Fit at full load only using temperature terms; local baseline |
| C-Quad | p2(x,y,r) | monomial gradient above | Useful nonlinear candidate; interactions require data |
| C-Cubic | p3(x,y,r) | monomial gradient above | Test only with adequate rank and blocked holdout; nonphysical extrapolation risk |
| C-Thermo | q/[q l+P0c+P2 r²], q=r A, l=(V/U-1)/eta | see quotient rule below | Proposed loss model, not Gordon–Ng; cannot identify losses from r=1 only |

C-Thermo explicit derivatives at fixed r: l_s=-V/(eta U²), l_t=V_t/(eta U). Let N=q l+P0c+P2 r². For j=s,t: q_j=r A_j, N_j=q_j l+q l_j, C_j=(q_j N-q N_j)/N². At fixed s,t: q_r=A, N_r=A l+2P2 r, C_r=(A N-q N_r)/N². At fixed actual q use q_j=0 and r_j=-r A_j/A, hence N_j=q l_j+2P2 r r_j, C_j=-q N_j/N². Loss terms nonnegative for proposed model, off/standby/cycling separate; no singular lift, eta>0, preferably <=1 when U,V are true refrigerant saturation temperatures. Fixed assumed approaches are not actual measured refrigerant temperatures. The model can exceed a physical COP bound if fit unconstrained; enforce consistency with true lift.

### Native C1–C3 details (do not silently change them)

[Simulator](../../../cooling_sim.py), lines around 190–305 at baseline da97fc6; fetched again before this specification. C1 C0 wet=6.1, dry=2.9. Native C2 U=s-2+273.15; V=max(t+12,25)+273.15 dry; wet V=max(t+range+2,25)+273.15 where t is tower outlet/ECWT and range is actual CW rise (or WB+approach instead of t in legacy approximation). eta=C0/[ (4.7+273.15)/(Vref_C-4.7) ], Vref_C wet=37,dry=47. V_t=1 above floor and 0 below; wet partial at fixed range, add range derivative if coupled. C2 is not a three-input fitted model.

Biquadratic B(a;s,t)=a0+a1 s+a2 s²+a3 t+a4 t²+a5 st, using RAW °C, not centered values for native/library coefficients. B_s=a1+2a2 s+a5 t; B_t=a3+2a4 t+a5 s.

| Native curve | CAPFT coefficients | EIRFT coefficients | G coefficients | valid s,t; rmin |
|---|---|---|---|---|
| dry ASHRAE baseline | 1.0433825,.0407073,.0004506,-.0041514,-.0000886,-.0003467 | .5961915,-.0099496,.0007888,.0004506,.0004875,-.0007623 | .141,.655,.203 | s 5–10; t 12.7–51.67; .25 |
| wet VSD | .4007341,.001148568,.0001049504,.05574667,-.001646131,.0013232 | .6287646,-.03024605,.0006137016,.01805826,.0001640653,-.0001113802 | .09299787,.3244475,.5818753 | s 4.44–8.89; t 12.78–35; .10 |
| wet vanes alternative | .1785912,-.05900023,-.0005946963,.09297889,-.002841024,.004974221 | .524511,-.02850126,.000803472,.01893133,.0001151629,-.00009340642 | .2619878,.2393605,.4988306 | s 4.44–8.89; t 12.78–35; .10 |

Native COP anchor s=6.67, t=35 dry/29.44 wet. Clamp t to fitted interval for native replay; derivative multiplier is 0 outside clamp and 1 inside. Native CHWS_CLAMP=False, thus s=12 extrapolates beyond ALL three stated CHWS fit limits; not validation. Native capacity denominator B(s,t_design) varies with s, not a fixed rating anchor. With H=B(s,t_design), A=Q_rated B(s,t)/H, A_s=Q_rated(B_s H-B H_s)/H², A_t=Q_rated B_t/H (apply clamp derivatives). Consequently A(s,t_design)=Q_rated at all s: this suppresses capacity sensitivity at the design sink as CHWS changes; retain native result as legacy, compare a physically rated fixed-anchor option below. Do not label as exact OEM CAPFT normalization.

For ideal native cycling 0<r<rmin: replace numerator r and G argument by rmin in C3/C4; C_r=0 in this region, T partials unchanged. Without cycling (false loading), C=K*r/[F G(rmin)] and C_r=K/[F G(rmin)]; do not mix rules. For n identical operating modules, r=q_total/(n A), P_total=n A F G(r)/(C0 F_ref G(1)) in continuous operation; select feasible n by minimum power, not continuous differentiation through the discrete choice. At fixed temps, optimum single-module COP in continuous range may occur at sqrt(g0/g2) if coefficients positive and optimum lies in range; not necessarily minimum bank power after staging. C3 relative PLR efficiency C(s,t,r)/C(s,t,1)=r G(1)/G(r) independent of temperature: structural assumption, not physics.

### Selectable chiller capacity factor (inside C)

A=Q_rated gamma(s,t). For a true fixed rating anchor gamma(sref,tref)=1. Options (centered x,y):
- constant gamma=1: A_s=A_t=0.
- linear gamma=1+a10 x+a01 y.
- quadratic add a20 x²+a11 xy+a02 y².
- cubic add a30 x³+a21 x²y+a12 xy²+a03 y³.
- equipment CAPFT gamma=B(s,t)/B(sref,tref); gradients Q_rated B_j/B_ref.
- direct catalog map A=I_Q(s,t); gamma=I_Q/Q_rated.
For the polynomial options, A_s/Q_rated=a10+2a20 x+a11 y+3a30 x²+2a21 xy+a12 y²; A_t/Q_rated=a01+a11 x+2a02 y+a21 x²+2a12 xy+3a03 y²; omit absent terms. If using unanchored regression of absolute capacity, normalize at its predicted reference rating, or refit with fixed rating constraint; disclose which. A_r=0 by definition of available full-load capacity. Constant capacity is a reduced baseline only. Typical warmer sink derates capacity and warmer CHWS raises it, but actual signs depend on equipment and limits; no extrapolation. Chiller capacity is not inferred from COP alone.

Bilinear interpolation for any map Z=Q or P: u=(s-s0)/(s1-s0), v=(t-t0)/(t1-t0); Z=(1-u)(1-v)Z00+u(1-v)Z10+(1-u)v Z01+uv Z11. Z_s=[(1-v)(Z10-Z00)+v(Z11-Z01)]/(s1-s0); Z_t=[(1-u)(Z01-Z00)+u(Z11-Z10)]/(t1-t0). One-sided derivatives at cell boundaries. Ratio map COP=I_Q/I_P, not interpolation of COP unless explicitly chosen. No extrapolation beyond OEM map.

### Crucial fixed-demand sensitivities

For ANY C(s,t,r), q=actual cooling, r=q/A, P=q/C:
- r_s|q=-r A_s/A; r_t|q=-r A_t/A; r_q=1/A.
- total C_j|q=C_j|r - C_r*r*A_j/A (j=s,t).
- P_j|q= -q/C²*(C_j|r - C_r*r*A_j/A).
- P_q|s,t=1/C - r*C_r/C² (marginal electricity, not generally 1/C).
- P_j|r=r A_j/C - q C_j/C²; P_r|s,t=A/C-q C_r/C².
At fixed CHWS and load, wet ambient derivatives additionally require the tower relation t=t(s,DB,WB,load,...); dC/dWB=C_t dt/dWB plus any other coupled terms. Do not confuse conditional fixed-PLR slope with operating cost slope at fixed heat. These formulas justify holding capacity option fixed for isolated COP sensitivity tests but not ignoring its impact in optimization.

## 3. C literature: explicit available equations and gradients

All EIR-derived literature COP curves use the C3 gradient rule with their native normalization; capacity only use matched source record CAPFT. Do not substitute a generic capacity curve and claim original literature reproduction. Previous comparison transcriptions (cop_extended/plot_cop.py and README in conversation artifact; not previously in repo) summarized below, source links provided for reproduction. COMNET coefficients use raw Fahrenheit, so F_s,F_t for Celsius multiply by 1.8. Their previous comparison rated to project COP 2.9 at (6.67 C,35 C), not a universal source native rating. COMNET Table 84/87 gives CHWS 40–54 F (4.44–12.22 C) and DB 40–115 F (4.44–46.11 C) for all three air-cooled records; earlier plots did not enforce these domains. Correct this in future replay. Historical EnergyPlus records use raw Celsius, native reference COP and output clamp; F derivative zero when output clamp active. The following arrays specify COP; matched CAPFT records newly retrieved below. The previous COP plots did not use them to convert fixed duty to PLR.

| Comparator | F coefficients in B order | G coefficients |
|---|---|---|
| COMNET scroll | .99006553,-.00584144,.00016454,-.00661136,.00016808,-.00022501 | .06369119,.58488832,.35280274 |
| COMNET reciprocating | .66534403,-.01383821,.00014736,.00712808,.00004571,-.00010326 | .11443742,.54593340,.34229861 |
| COMNET screw | .13545636,.02292946,-.00016107,-.00235396,.00012991,-.00018685 | .03648722,.73474298,.21994748 |
| E+ McQuay AGZ013BS | .7096127963,-.0195088672,.0006095844,.0026697339,.0003311083,-.0004551415 | 0,1,0 |
| E+ York YCAL0019EE | -.5031197853,.0419759636,-.0008110133,.0556014617,-.0002121322,-.0016587157 | 0,1,0 |
| E+ Trane CGAM20 | .609429307,-.0010745365,-.0000580474,-.0003768051,.0004576827,-.0005942491 | .0546,.7604,.1871 |

For last three, C=Cref*r/(F G), Cref=2.67,2.9,2.96 respectively; s domains [5.56,10],[4.44,10],[5.56,10], t [23.89,46.11],[23.89,51.67],[4.44,46.11]; F output limits [.7193,1.3343],[.6711,1.5625],[.5449,1.4201]; earlier plots restricted r=.25–1. First two G=r hence C_r=0. These are three machines, not three levels of complexity. Source: [EnergyPlus 7.1 mirror](https://github.com/joshwentz/virtualpulse/blob/master/EnergyPlus-7-1-0/DataSets/AirCooledChiller.idf); [EnergyPlus Electric:EIR reference](https://bigladdersoftware.com/epx/docs/22-1/engineering-reference/chillers.html).

### Matched external capacity coefficients (newly retrieved)
Use A=Q_rated*B(a;s,t), with native curve units, output clamp when specified, and source reference conditions. For COMNET use Fahrenheit inputs (multiply Celsius gradients by 1.8); for historical E+ use Celsius. A_j=Q_rated B_j inside valid unclamped branch, zero if output clamp active. If comparing a newly rating-anchored model, divide by B at the fixed rating anchor and label adjustment. Never divide by B(s,t_design) except to reproduce legacy.

| Record | CAPFT coefficients in B order | Reference and limits |
|---|---|---|
| COMNET scroll | .40070684,.01861548,.00007199,.00177296,-.00002014,-.00008273 | equipment rating; CHWS 40–54 F, DB 40–115 F |
| COMNET reciprocating | .57617295,.02063133,.00007769,-.00351183,.00000312,-.00007865 | same domain |
| COMNET screw | -.09464899,.03834070,-.00009205,.00378007,-.00001375,-.00015464 | same domain |
| E+ McQuay AGZ013BS | .9425959488,.0471425373,.0000863539,-.0040432836,-.0000207249,-.0003989552 | 47.126 kW; CAPFT output [.8731,1.2164] |
| E+ York YCAL0019EE | -.4444262475,.1047270584,-.0021697935,.0769278202,-.0011992838,-.0014306494 | 54.160 kW; CAPFT output [.4091,1.2338] |
| E+ Trane CGAM20 | 1.0020652868,.0290829382,.0004981323,.0009088235,-.0001680612,-.0001752731 | 68.930 kW; CAPFT output [.8316,1.3367] |

Sources: [COMNET Table 84, 87, 89](https://comnet.org/index.php/modeling-guidelines/382-chillers), [historical E+ AirCooledChiller.idf](https://raw.githubusercontent.com/joshwentz/virtualpulse/master/EnergyPlus-7-1-0/DataSets/AirCooledChiller.idf), fetched in this revision. All three E+ reference conditions are 6.67/35 C, temperature bounds as above. Native min unloading .10,.10,.25 respectively; EIRFPLR curve input bounds .15–1,.15–1,.25–1, respectively. Do not claim exact low-load native replay based on the prior restricted .25–1 plots. COMNET default minimum unloading scroll/recip .25, screw .15. These are engineering records, not independent physical measurements. No new COP ranking run with these capacity curves.

**C-WaterSplit** (previous source-code transcription; [hybrid_model.py](https://github.com/LukeJYK/IPDPS26_WaterSplit/blob/main/hybrid_model.py)):
C=.89 max(1.5,Z), Z=2.5+.002 v²-4.5 l²+3.5 l-.15 v+.1 l v, v=WB+10 dry branch, l=native load fraction. For Z>1.5: C_v=.89(.004v-.15+.1l); C_l=.89(-9l+3.5+.1v); C_s=0; otherwise all zero, undefined classical derivative at kink. DB sensitivity is not native; with illustrative WB=DB-8, C_DB=C_v; otherwise chain with psychrometric mapping. l not necessarily r. Retain as conditional literature comparator; cannot independently model CHWS or use unverified equipment caps.

**C-Wang** (2026, [doi](https://doi.org/10.1016/j.apenergy.2025.127154), Eq.10/Table 1, previously transcribed): let q=absolute kW, s,t raw °C. C=-2.93493+.01208q+.43867s+.2507t-4.56714e-6 q²-.00891s²+.00182t²+7.81349e-4 qs-5.40143e-4 qt-.02117st.
C_q=.01208-9.13428e-6 q+7.81349e-4 s-5.40143e-4 t;
C_s=.43867-.01782s+7.81349e-4 q-.02117t;
C_t=.2507+.00364t-5.40143e-4 q-.02117s.
For nominal l=q/510, C_l=510 C_q. If instead using available-capacity r, C_r=A C_q; fixed-r temperature gradient adds r A_j C_q. Mixed q,t derivative -5.40143e-4 nonzero. Preserve source temperature definition and load basis; earlier plot assumes CHWS corresponds to source water outlet and DB 5–35 C; full calibration bounds unavailable. No independent raw lab data. May predict nonphysical COP outside domain; not proof of interacting model superiority.

**C-Gordon-Ng (published simplified variant, pending calibration)**: [Energies 2020 Eq.22–24](https://www.mdpi.com/1996-1073/13/9/2135), [ASHRAE handbook](https://handbook.ashrae.org/handbooks/f17/si/F17_Ch19/f17_ch19_si.aspx). Use U=leaving evaporator water K,V=entering condenser water K, q=evaporator duty, S=entropy-generation coefficient, Lk=equivalent heat leak, R=effective thermal resistance. Treat fitted S,Lk,R as constants. P=R(q²+qP)/U + S V + (q+Lk)(V/U-1). Explicit N=R q²/U+S V+(q+Lk)(V/U-1), H=1-Rq/U, P=N/H, C=qH/N. N_U=-(R q²+(q+Lk)V)/U²; N_V=S+(q+Lk)/U; N_q=2Rq/U+V/U-1. H_U=Rq/U²,H_V=0,H_q=-R/U. For j=U,V,q, P_j=(N_j H-N H_j)/H², C_j=(q_j H+q H_j)/N-q H N_j/N², q_q=1, q_U=q_V=0. Require H>0, P>0 and valid equipment state; use fixed-load or PLR chain rule. This is a specific published simplified variant, not every GN variant. Fit only with adequate load/temperature data.

**C-Chan-Yu**: [Applied Energy 83 (2006) 265–279](https://www.sciencedirect.com/science/article/pii/S0306261905000218) explicitly treats screw compressor control and off-design UA; full equation set and calibrated parameters not acquired here. A generic refrigeration identity COP=q/P is NOT a reproduction. For a verified native residual F(z;s,t,q)=0 and output COP=h(z;s,t,q), derivatives are z_j=-F_z^{-1}F_j and C_j=h_j+h_z z_j on nonsingular branches. Exact native formula/gradient remains pending. **C-ASHRAE205** standardized multidimensional map: pending specific equipment representation/axes; local multilinear map gradients above generalize to any axis; no claim of evaluated source. Do not invent missing capacity coefficients or fit results. Additional source models from parent register remain whole-system comparisons.

## 4. E models: explicit EIR with capacity options

Under fixed active P0>0, at full achievable duty or ideal cycling between off and the fixed active point, E=P0/B and B=P0/E. For actual q<=B, ideal cycling duty fraction u=q/B and Pavg=uP0=q E. If continuous active operation with bypass, P=P0 and E_actual=P0/q (NOT P0/B). No power at q=0 in ideal model; standby/natural convection/always-on pump not covered. EIR undefined at q=0. Active cap and EIR cannot be chosen independently.

Dry capacity physical screen: D=Tr-DB; B=0 if D<=0, and 0<=B<=M D for D>0. Limit by equipment and fluid flow, freeze/operating constraints. The available duty is NOT actual demanded duty; impose q<=B and no overcooling, e.g. common loop q<=Cw(Tr-s)=L. A physically screened capacity must define E=P0/B again, not the unscreened polynomial. Rating factor gamma_e=B/B_rated at known rating D_ref and specified flow/speed; B_rated is not necessarily a hard ceiling at colder conditions.

| E ID | Active/cycling EIR E(D), D>0 | Implied raw available capacity B | dE/dD |
|---|---|---|---|
| E1 | beta0 | P0/beta0 | 0 |
| E2 | beta0+beta1 D | P0/E | beta1 |
| E3 | beta0+beta1 D+beta2 D² | P0/E | beta1+2 beta2 D |
| E4 | beta0+beta1 D+beta2 D²+beta3 D³ | P0/E | beta1+2 beta2 D+3 beta3 D² |
| E5 | P0/[Cw(D-Ad)] | Cw[D-Ad]_+, then physical screen | -P0/[Cw(D-Ad)²] when D>Ad and unbounded branch |
| E6 | P0/(K D) | K D | -P0/(K D²) |
| E7 | P0/(epsilon M D) | epsilon M D | -P0/(epsilon M D²) for constant epsilon |
| E8 | P_map/B_map | B_map | quotient rule; allow dependence on Tr and DB separately |

Legacy dry fan relation P_f=.02*Q_e was a proportional-power model, not fixed active power. Retain that old comparator as legacy and do not reinterpret it as a fixed-speed device. For E1–E4 require E>0 and E>=P0/(M D) in admitted region, with E'<=0 if imposing monotone B. Otherwise reject candidate at that condition or explicitly define B=min(P0/E,M D,other equipment bounds) and recompute E; screening changes the polynomial curve. Finite E1–E4 cannot satisfy positive-P0 physical capacity all the way to D=0. They are local empirical baselines, not global models. All raw derivatives above become piecewise at screening. General B_D=-P0 E_D/E²; B_Tr=B_D, B_DB=-B_D; E_Tr=E_D, E_DB=-E_D. At a physical upper-bound branch B=M D, B_D=M, E_D=-P0/(M D²). Where B=0, EIR not defined. Capping at constant rating gives B_D=0; avoid needless cap if rating not an upper limit. E5 may violate air-side energy transfer without the M screen; constant approach is an approximation, not actual UA.

### Selectable dry economizer capacity factors inside E

These are alternative ways to parameterize the SAME E/capacity relationship, not an independent Cartesian product at fixed P0. Positive D branch below; E=P0/B for every row; E_D=-P0 B_D/B², gamma_D=B_D/B_rated.

| Capacity option | Raw B(D) | B_D |
|---|---|---|
| Constant | B_rated (screen physical bound) | 0 |
| Approach | Cw(D-Ad), D>Ad | Cw |
| Linear | k1 D | k1 |
| Quadratic | k1 D+k2 D² | k1+2k2 D |
| Cubic | k1 D+k2 D²+k3 D³ | k1+2k2 D+3k3 D² |
| NTU | epsilon M D | epsilon M if fixed epsilon |
| Manufacturer | I_Q(Tr,DB) | map partials (section 2) |

Through-origin capacity polynomial is better motivated than a polynomial in EIR: enforces zero heat at D=0 before screening and naturally generates EIR divergence. Enforce 0<=B<=M D, B_D>=0 over calibration interval if appropriate, reference rating and real freeze limits. If B depends on Tr and DB separately, use independent partials rather than D-only assumptions. With fixed P0, E_j=-P0 B_j/B²; E8 with variable map power E_j=P_map,j/B-P_map B_j/B². If using nonconstant P_map at fixed fan/flow, justify measured effect (e.g., motor load/fluid properties); not compatible with strict constant-P0 assumption.

### Operational sensitivities (dry)

For fixed common Cw, Tr=s+L/Cw, so D_s=1,D_DB=-1,D_L=1/Cw. Therefore for D-only B and E: B_s=B_D,B_DB=-B_D,B_L=B_D/Cw; E_s=E_D,E_DB=-E_D,E_L=E_D/Cw. These are at fixed other inputs. Under ideal cycling P=q E(D), partial q at fixed D=E; P_D|q=q E_D. At fixed s,DB when L changes and q also changes, dP/dL=E dq/dL+q E_D/Cw. If q=min(L,B(D)), derivative follows the active bound; q_L=1 on load-limited branch and B_D/Cw on capacity-limited branch; if full available duty P=P0 and dP/dL=0 within that branch. Under continuous bypass P=P0 when active, P_j=0 within that regime; E_actual,q=-P0/q². Do not differentiate across switch off. At fixed P0, large EIR near capacity zero is not unbounded actual power: q<=B. For full cooling without chiller, require B>=L; if only precooling, residual chiller duty L-q. Explicitly differentiate load/target constraints separately.

### Dry NTU literature (E-EnergyPlus FluidCooler / E-Modelica DryCoil)

[EnergyPlus 25.1 fluid cooler](https://bigladdersoftware.com/epx/docs/25-1/engineering-reference/cooling-towers-and-evaporative-fluid-coolers.html): crossflow both unmixed approximation, n=UA/M, c=M/max(Cw,Ca), eta=n^0.22, z=c n^0.78, h=n^0.22/c, F=h*(exp(-z)-1); epsilon=1-exp(F). For n,c>0,
F_n=(.22 h/n)(exp(-z)-1) - h exp(-z)*.78 z/n;
F_c=-(h/c)(exp(-z)-1) - h exp(-z)*z/c;
epsilon_n=-exp(F) F_n, epsilon_c=-exp(F) F_c.
The fluid-cooler manual prints eta=n^-0.22 alongside division by eta, inconsistent with its own general crossflow correlation. [EnergyPlus FluidCoolers.cc implementation](https://github.com/NatLabRockies/EnergyPlus/blob/develop/src/EnergyPlus/FluidCoolers.cc) was fetched and confirms ETA=NTU^0.22, A=c*NTU/ETA; the expression and derivatives here follow that implementation, not the manual typo. At c->0 limit epsilon=1-exp(-n), epsilon_n=exp(-n). Fixed n,c -> derivatives in section 4; if properties vary, B_j=M epsilon D_j+D(epsilon M_j+M(epsilon_n n_j+epsilon_c c_j)); n_j=UA_j/M-UA M_j/M², c_j=M_j/Cmax-M Cmax_j/Cmax². Derivatives at min/max tie are branch-dependent. E-Modelica uses configurable effectiveness relation and series convective resistances UA=(1/haA+1/hwA)^-1; documented default flow exponents .8 air,.85 water; see [Buildings DryCoilEffectivenessNTU](https://simulationresearch.lbl.gov/modelica/releases/v10.1.1/help/Buildings_Fluid_HeatExchangers.html). At fixed flow and temperature-independent hA, UA constant, so E6=E7=steady NTU linear capacity exactly if K=epsilon M. Different topology may give different K, not extra temperature dependence. Do not claim a native dynamic Modelica reproduction. Manufacturer map E-Manufacturer uses map gradients, pending equipment data. The NTU relation and fixed approach are not a license to transfer wet-bulb into a dry sensible exchanger.

## 5. Wet E literature: explicit tower + HX closure and sensitivities

The dry bound M*(Tr-DB) does not apply to evaporative towers. Wet economization requires a wet tower, intermediate loop and liquid-liquid HX. Let Tco cold tower water, Tci hot tower water, Ct=tower-water heat capacity rate, Hx=epsilon_HX min(Cw,Ct), q=heat through HX. Neglect incremental pump heat in this illustrative closure; actual tower heat q_t=q+allocated pump heat. Fixed flows/UA. q=Hx(Tr-Tco) when positive; Tci=Tco+q/Ct; reject when outside tower/HX/freezing/flow domain. Fixed electrical P0 implies E=P0/q and E_j=-P0 q_j/q². Water mass/enthalpy balances remain separate W models.

**Wet fixed approach:** Tco=WB+A_tower; q=Hx[Tr-WB-A_tower]_+; q_Tr=Hx,q_WB=-Hx,q_DB|WB=0 active; q_s=q_Tr at fixed L, q_L=q_Tr/Cw. Can instead use two effective approaches for legacy approximation; do not double-count HX if explicit Hx used. Use target constraint q<=L.

**YorkCalc and CoolTools** ([EnergyPlus 25.1 tower correlations](https://bigladdersoftware.com/epx/docs/25-1/engineering-reference/cooling-towers-and-evaporative-fluid-coolers.html), Table 1 coefficients and Table 2 domain): A=approach(WB,Rg,flow ratios), Rg=q/Ct. YorkCalc polynomial A=sum_{i,j,k=0..2} a_ijk WB^i Rg^j LG^k (27 terms; source ordering i fastest, then j then k). CoolTools A=sum_{i+j+k+l<=3} a_ijkl FRair^i FRwater^j WB^k Rg^l (35 terms; use source order, i descending within total degree for each fixed water/WB/range group as printed, not arbitrary coefficient ordering). Both derivatives are exact monomial gradient from section 2. At fixed flows LG,FRair,FRwater constants, collapse to A(WB,Rg); YorkCalc degree up to 2 per variable, CoolTools total degree <=3. Solve implicit q=Hx[Tr-WB-A(WB,q/Ct)]. On positive nonsingular branch J=1+Hx A_Rg/Ct, q_Tr=Hx/J, q_WB=-Hx(1+A_WB)/J, q_DB|WB=0. If J near zero or negative, flag instability/nonphysical branch; do not pretend smooth unique solution. Domain: source standard CoolTools WB -1..26.7, Rg 1.1..11.1 C; YorkCalc WB -34.4..26.7, Rg 1.1..22.2 C plus approach and flow-ratio bounds. Not validated outside source domains. Native coefficients not reproduced here; link source table rather than invent values.

**Merkel**: reduced counterflow tower energy/enthalpy equation (neglect evaporation mass loss in water-side heat capacity, Lewis relation approximation). h_a(T)=h_in+(Ct/m_a)(T-Tco). Residual M(Tco,q,weather)= integral from Tco to Tco+q/Ct of cp_w/[h_sat(T)-h_a(T)] dT - Me =0; Me effective Merkel number determined by equipment and flow. q=Hx(Tr-Tco) forms second residual. h_in=h(DB,WB,p), h_sat saturated air enthalpy; require positive enthalpy driving force and valid domain. For explicit derivatives let z=Tco, k=Ct/m_a, v=z+q/Ct, f(T)=cp_w/[h_sat(T)-h_in-k(T-z)]. M_z=f(v)-f(z)-integral cp_w*k/[h_sat-h_a]^2 dT (at fixed q, Me); M_q=f(v)/Ct; M_j=integral cp_w*h_in,j/[h_sat-h_a]^2 dT for weather j (fixed z,q,Me). If Me varies subtract Me_j. Along HX q=Hx(Tr-z), differentiate: z_Tr= -M_q Hx/(M_z-M_q Hx); q_Tr=Hx(1-z_Tr); z_j=-M_j/(M_z-M_q Hx) for weather at fixed Tr, q_j=-Hx z_j. These are derivatives of this explicitly stated reduced Merkel formulation, not a claim of exact EnergyPlus implementation. Actual native Merkel equipment UA corrections, water mass transfer and fan power must be separately checked.

**Braun:** repository [cooling_sim.py](../../../cooling_sim.py) braun_table/braun_op maps load fraction, DB, WB to (evaporation intensity, fan fraction, Tco), using trilinear interpolation and control-dependent calibration. At fixed fan use fan_max, fixed-water-flow variant must be generated anew: the native table has flow_frac=max(fmin,load fraction), NOT fixed flow. For any fixed-flow Tco=G(q/Cref,DB,WB), solve q=Hx(Tr-G); J=1+Hx G_q (G_q includes 1/Cref); q_Tr=Hx/J, q_DB=-Hx G_DB/J, q_WB=-Hx G_WB/J. Trilinear derivative is weighted face difference / cell width in each axis; apply clamp and WB<=DB chain rule, one-sided at grid boundaries. Native Braun psychrometric solver/parameters are in refine_water_validation.py; no claim of new fixed-flow calibration or closed wet EIR validation. E-Braun, E-Merkel, E-YorkCalc, E-CoolTools are tower-plus-HX comparators, not standalone EIR equations.

## 6. Numerical evaluation: new full-load catalog interpolation check

Using the prior 92 air-cooled catalog points (TICA 54, Daikin 30, Trane 8), fit DIRECT COP and absolute available capacity separately by ordinary least squares, monomial basis total degree d=0..3, using centered/scaled temperatures (s-7)/10,(DB-35)/10. Test by withholding each interior CHWS level or DB level separately; same held-out points for each eligible degree, repeated points counted across folds. No anchor constraint in this diagnostic; not final anchored capacity model. Power prediction uses observed cooling q/C_pred to isolate efficiency error, not simultaneous capacity prediction. WAPE=100 sum|prediction-observation|/sum observation. Trane power inferred from rounded package COP. No new OEM acquisition; Daikin and Trane transcriptions from earlier comparison, TICA from [catalog audit](../../../../../independent_reference_audit/chiller_gate4/benchmark.py). All full load only; rank check every fold; no PLR term can be separately identified.

| Dataset | degree | held-out predictions | COP WAPE % | capacity WAPE % | conditional power WAPE % |
|---|---:|---:|---:|---:|---:|
| TICA | 0 | 78 | 18.8182 | 10.0891 | 19.1619 |
| TICA | 1 | 78 | 4.5707 | 3.2014 | 4.3328 |
| TICA | 2 | 78 | 4.2638 | 1.4943 | 4.4896 |
| TICA | 3 | 78 | 1.9435 | 0.6767 | 1.8451 |
| Daikin | 0 | 38 | 13.8805 | 7.2421 | 13.8368 |
| Daikin | 1 | 38 | 0.7213 | 0.5287 | 0.7272 |
| Daikin | 2 | 38 | 0.0917 | 0.0650 | 0.0940 |
| Daikin | 3 | 38 | 0.0146 | 0.0146 | 0.0151 |
| Trane | 0 | 4 | 10.0840 | 4.2124 | 10.0671 |
| Trane | 1 | 4 | 1.1204 | 0.2946 | 1.1151 |
| Trane | 2 | 0 | rank deficient | rank deficient | rank deficient |
| Trane | 3 | 0 | rank deficient | rank deficient | rank deficient |

Zero nonpositive predictions among eligible held-out rows. Minimum fold rank: TICA/Daikin 1,3,6,10; Trane 1,3,5,6 (required 1,3,6,10). Trane has only two CHWS levels and no interior CHWS row; four held-out points are very weak evidence. Daikin near-perfect catalog interpolation suggests smooth tabulated manufacturer function, NOT metered predictive accuracy. TICA direct COP quadratic improves COP slightly but worsens conditional power relative to linear; metric matters. Cubic improves both COP/capacity here for TICA and Daikin but do not generalize. No wet fits or E fits executed here; no full operational replay.

Reproduction of calculation: run from this directory with the committed [catalog_points.csv](catalog_points.csv), transcribed from the prior cop_extended artifact (92 rows, identical inputs up to floating-point representation). Source provenance: TICA TAS340BH 340/105 kW correction table in repository audit (105/109 kW nominal discrepancy retained as caveat); [Trane CGAM100 60 Hz Table 6](https://www.scribd.com/document/874674858/Cgam-20-130-Ton-p-Catalog-2011), COP includes fans and controls, rounded; [Daikin McQuay AWS280 50 Hz CAT 600 Table 13](https://device.report/m/f8f6041eeca19fe4273e13c6645a8217e90c2981dce6643585c87f7ef0829d0b). No independent OEM authentication in this revision.
```python
import numpy as np
import pandas as pd
p = pd.read_csv("catalog_points.csv")
for name,g in p.groupby("dataset"):
    x=(g.CHWS_C.to_numpy()-7)/10
    y=(g.DB_C.to_numpy()-35)/10
    q,c,w=(g[k].to_numpy() for k in ["capacity_kW","COP","input_kW"])
    folds=[x==v for v in np.unique(x)[1:-1]]+[y==v for v in np.unique(y)[1:-1]]
    for d in range(4):
        terms=[(i,j) for i in range(d+1) for j in range(d+1-i)]
        X=np.stack([x**i*y**j for i,j in terms],axis=1)
        errors=np.zeros(3); totals=np.zeros(3); n=0; ranks=[]
        for m in folds:
            rank=np.linalg.matrix_rank(X[~m]); ranks.append(rank)
            if rank<len(terms): continue
            cp=X[m]@np.linalg.lstsq(X[~m],c[~m],rcond=None)[0]
            qp=X[m]@np.linalg.lstsq(X[~m],q[~m],rcond=None)[0]
            errors+=np.array([abs(cp-c[m]).sum(),abs(qp-q[m]).sum(),abs(q[m]/cp-w[m]).sum()])
            totals+=np.array([c[m].sum(),q[m].sum(),w[m].sum()])
            n+=m.sum()
        print(name,d,n,min(ranks),100*errors/totals if n else "rank deficient")
```

### Numerical sensitivity checks
Executed [check_sensitivities.js](check_sensitivities.js) logic with central differences on smooth interior states: 819 scalar comparisons passed, maximum scaled error 2.967758e-9 (threshold 1e-6; metric abs(FD-analytic)/max(1,abs(FD),abs(analytic))). Counts: C3 243, legacy CAPFT 162, C3 fixed-duty power 243, C2 18, Wang 81, crossflow NTU 24, E reciprocal capacity 12, simplified Gordon-Ng 36. These checks validate selected derivative algebra against the stated functions, NOT equipment accuracy, all branches, source model fidelity, wet implicit derivatives, or optimal decisions. Run node check_sensitivities.js. No claim of automatic differentiation or test coverage of every model.

## 7. Decisions / critical assessment

- Retain C1 and C2 as minimal references; compare C3, calibrated direct/inverse COP polynomial and C4 equipment maps as meaningful candidates. C3 native capacity denominator and CHWS extrapolation are important deficiencies, not reasons to quietly modify legacy. Refit fixed-rating CAPFT or map; compare native and matched calibration. C-Thermo and Gordon-Ng are worthwhile independent physics alternatives but need load data. Do not fit 20 coefficients to a single r plane.
- For E at fixed active flows and power, the most defensible reduced model is E6/E7 (one effective conductance) plus known P0. A measured rating at nonzero D gives K=B_rated/D_ref; this identifies only K, not separately UA, airflow and water-side coefficients. If no measured power, use equipment rating and explicitly label assumption. E5 is a useful engineering comparator; E1–E4 local baselines must be screened. Quadratic/cubic CAPACITY fits through zero are better candidates than unrestricted direct EIR polynomials because they honor the zero-driving-force limit. Compare only identifiable independent alternatives; E6/E7 duplicate one another under fixed UA and flows. Wet requires real tower+HX closure, not replacing DB with WB.
- Do not claim fixed-flow EIR accuracy from SOLhycool variable-flow/combined-fan pilot diagnostics. Almeria tower measurements may support component fits, not automatically full wet economizer EIR. Collect or select comparable fixed speed/flow, multiple temperature differences, independently measured thermal duty and power, same topology and boundaries; assess rank and held-out blocks. Fit capacity and power jointly only if power varies; at fixed P0 derive one from the other. Revisit fan power exponent and UA(flow) when variable controls are explicitly introduced.
- Accuracy metric is not operational sufficiency. Compare capacity feasibility, worst residual, errors in COP/EIR, power, and later reference-evaluated operational regret on matched feasible decisions. Include sensitivity checks in calibrated domain; finite differences away from switches, not at discontinuities. Distinguish analytic derivatives, measured sensitivity, and optimizer value gradients.
- Literature equations included where recoverable, with coefficient provenance and derivatives. Remaining source-specific Chan-Yu equations, ASHRAE205 map selection, wet correlation coefficient tables and new fixed-flow wet/dry calibration are explicitly pending. No source-specific formula invented to fill these gaps. This appendix provides explicit proposed formulas and derivative rules, not certification of every literature implementation.
