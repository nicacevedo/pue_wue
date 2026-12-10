"""Independent illustrative tests; not facility calibration. Python standard library only."""
import math, json, csv
from pathlib import Path
D=Path(__file__).parent
# A11: series waterside HX, constant flow, optimistic fixed approach; no capacity limit except load.
rows=[]
for wb in range(2,19):
    q=1000; ts=12; tr=18; approach=5; cop=5
    frac=max(0,min(1,(tr-wb-approach)/(tr-ts)))
    p_binary=0 if wb+approach<=ts else q/cop
    p_integrated=q*(1-frac)/cop
    rows.append(dict(wetbulb_C=wb,economizer_fraction=frac,binary_compressor_kW=p_binary,integrated_compressor_kW=p_integrated))
# A12: saturated exhaust approximation (EnergyPlus conceptual model). Standard pressure; no fan heat, no water enthalpy correction, no tower sizing or capacity model.
def ps(t): return .61094*math.exp(17.625*t/(t+243.04))
def w(t,rh):
    pv=rh*ps(t); return .62198*pv/(101.325-pv)
def h(t,ww): return 1.006*t+ww*(2501+1.86*t)
def root(fun,lo=-30,hi=65):
    for _ in range(100):
        m=(lo+hi)/2
        if fun(m)>0: hi=m
        else: lo=m
    return (lo+hi)/2
psy=[]
for t,rh in [(15,.8),(25,.7),(30,.3),(35,.25),(35,.7),(40,.2)]:
    wi=w(t,rh); hi=h(t,wi)
    # thermodynamic wet bulb approximation: adiabatic saturation with liquid water enthalpy.
    wb=root(lambda x:h(x,w(x,1))-hi-(w(x,1)-wi)*4.186*x)
    for air in [50,80,110]:
        q=1000; ho=hi+q/air; to=root(lambda x:h(x,w(x,1))-ho)
        e=air*(w(to,1)-wi)*3600/q
        wf=wb*1.8+32; reg=-.0001896*wf**2+.03095*wf+.4442
        psy.append(dict(drybulb_C=t,RH_pct=rh*100,wetbulb_C=wb,dry_air_kg_s=air,exhaust_C=to,hot_water_C=wb+3+6,temperature_screen_pass=to<=wb+9,evap_L_per_kWh_th=e,regression_L_per_kWh_th=reg))
# A13: 1 MWh IT and PUE=1.3, two hours with gas and wind/solar only. Factor assignments illustrative, medians historical.
# A has 60% gas wet; B 90% gas dry. Same direct water, excluded from ranking.
gal=3.785411784/1000
sc=[]
for hour,share,factor in [('A',.6,205*gal),('B',.9,2*gal)]:
    sc.append(dict(hour=hour,gas_share=share,baseline_L=1300*share*.795,technology_specific_L=1300*share*factor))
# A14: incremental vs average attribution. Illustrative regional mixes; no dispatch claims.
# identical 1 MWh flexible electricity; average mix and marginal technology explicitly different.
margin=[dict(hour='A',average_L=1000*(.2*.795),marginal_L=1000*.776),dict(hour='B',average_L=1000*(.8*.795),marginal_L=1000*.00757)]
res={'A11_partial_economizer':rows,'A12_tower_psychrometrics':psy,'A13_grid_factor':sc,'A14_average_vs_marginal':margin}
for name,rr in res.items():
    with (D/(name+'.csv')).open('w') as f:
        wr=csv.DictWriter(f,fieldnames=list(rr[0]));wr.writeheader();wr.writerows(rr)
(D/'results.json').write_text(json.dumps(res,indent=2)+'\n')
print('A11',rows[6:12]);print('A12 screened'); print(*[r for r in psy if r['temperature_screen_pass']],sep='\n');print('A13',sc,'A14',margin)
