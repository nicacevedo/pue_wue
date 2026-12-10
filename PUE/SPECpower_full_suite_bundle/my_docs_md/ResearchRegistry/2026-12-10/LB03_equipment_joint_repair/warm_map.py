"""Published Zhang et al. 2024 Tables 4–5 (CC BY 4.0) and EnergyPlus v25.1.0 native curve comparison.
Fixed cooling-capacity assumption for part-load illustration ONLY. No native flow correction or full plant certification.
"""
import sys,numpy as np,pandas as pd
from pathlib import Path
from scipy.interpolate import RegularGridInterpolator
R=Path(__file__).parent;root=Path(sys.argv[1]);sys.path.insert(0,str(root/'src'));import project_model as pm
Ts=np.array([7,10,12,15]);Tc=np.array([18,22,24,28,32]);COP=np.array([[7.021,6.310,6.207,5.979,5.478],[8.020,7.182,6.407,6.154,5.807],[9.729,8.554,7.964,7.071,6.208],[11.438,9.908,9.298,8.073,7.034]])
r=np.array([.15,.2,.3,.4,.5,.6,.7,.8,.9,1]);pf=np.array([.165,.195,.262,.328,.398,.480,.580,.698,.843,1])
I=RegularGridInterpolator((Ts,Tc),COP,bounds_error=False,fill_value=np.nan)
assert np.allclose(I(np.array([(x,y) for x in Ts for y in Tc])),COP.ravel())
pd.DataFrame([dict(CHWS_C=x,ECWT_C=y,COP=COP[i,j]) for i,x in enumerate(Ts) for j,y in enumerate(Tc)]).to_csv(R/'zhang_table5.csv',index=False);pd.DataFrame({'PLR':r,'full_power_fraction':pf}).to_csv(R/'zhang_table4.csv',index=False)
a=pm.CURVES['w'];rows=[]
for t in Tc:
 for pl in [.2,.5,.8,1]:
  c=float(I([[12,t]])[0]);z=1000/c*np.interp(pl,r,pf);legacy=1000*pm.biq(a['eir'],12,t)*pm.quad(a['plr'],pl)/(a['cop']*pm.biq(a['eir'],*a['rating'])*pm.quad(a['plr'],1));rows.append(dict(CHWS_C=12,ECWT_C=t,PLR=pl,assumed_available_capacity_kW=1000,p_Zhang_kW=z,p_legacy_kW=legacy,COP_Zhang=1000*pl/z,COP_legacy=1000*pl/legacy,legacy_domain_flag=True))
pd.DataFrame(rows).to_csv(R/'warm_map_comparison.csv',index=False)
print(pd.DataFrame(rows).query('PLR==1').to_string(index=False));print(pd.DataFrame(rows).query('ECWT_C==28').to_string(index=False))
# Native air map Carrier 30RB90 (fixed-flow reference; original capacity and COP; no rerating).
air=dict(capacity=303.8,cop=2.9,cap=[.9147680745,.0650103251,-.0009950221,-.0022085921,-.0000971578,-.0004371708],eir=[.9587729048,-.0221628666,.0015913506,-.0166246578,.0007154719,-.0007694163]); rows=[]
for t in [29.44,35,40,45,48.89]:
 cap=air['capacity']*np.clip(pm.biq(air['cap'],12,t),.7549,1.3295);eir=np.clip(pm.biq(air['eir'],12,t),.7578,1.6363)/air['cop'];rows.append(dict(CHWS_C=12,DB_C=t,capacity_kW=cap,full_load_kW=cap*eir,COP=1/eir,reference_evaporator_flow_m3s=.013))
pd.DataFrame(rows).to_csv(R/'native_air_map.csv',index=False);print(pd.DataFrame(rows).to_string(index=False))
