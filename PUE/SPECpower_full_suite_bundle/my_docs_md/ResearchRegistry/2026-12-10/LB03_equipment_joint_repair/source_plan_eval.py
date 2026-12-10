"""Recompute original plan under its planning model and C3-W0, separate constraint violations."""
import sys,numpy as np,pandas as pd
from pathlib import Path
R=Path(__file__).parent;root=Path(sys.argv[1]);sys.path.insert(0,str(root/'src'));import project_model as pm
src=(root/'src/extra_checks.py').read_text();exec(src[src.index('CPU='):src.index('power=[];IT={}')]);peak=pd.read_csv(R/'joint_config.csv').peak_it_kW.iloc[0];caps=pd.read_csv(R/'joint_config.csv').set_index('case').cap_m3;weather=pd.read_csv(root/'inputs/shared_weather.csv');a=pd.read_csv(R/'joint_hourly.csv').query("policy=='original'");models={'P1-C1-W1':(1,1,1),'P2-C2-W2':(2,2,2),'P3-C3-W3':(3,3,3),'P3-C3-W4':(3,3,4),'P3-C3-W0':(3,3,0)};rows=[]
for (case,model),g in a.groupby(['case','model'],sort=False):
 g=g.sort_values('hour');w=weather[weather.case==case].sort_values('hour');db=w.db.to_numpy();wb=w.wb.to_numpy();price=w.price.to_numpy();x=xweb+g.batch.to_numpy();tr=g.training.to_numpy();s=g.share.to_numpy();hx=g.hx.to_numpy().astype(bool);assert np.isclose(g.batch.sum(),3.6) and tr.sum()==20
 for label,(p,c,e) in [('planning',models[model]),('reference',(3,3,0))]:
  P=1.07*(sum(n*pmx*f(x,p,cf) for n,pmx,*cf in CPU.values())+1.5*sum(n*pmx*f(inf,p,cf) for n,pmx,_,*cf in GPU_INF.values())+1.5*sum(n*np.where(tr,pmx*f(1.,p,cf),idle) for n,pmx,idle,*cf in GPU_TR.values()));v=pm.plant(db,wb,P,s,c,e,hx,4.,peak=peak,capshare=(.5,.5));E=v['E'].sum()/1000;cost=(v['P']*price+3.5*v['E']/1000).sum();rows.append(dict(case=case,model=model,evaluator=label,IT_MWh=P.sum()/1000,energy_MWh=v['P'].sum()/1000,peak_kW=v['P'].max(),water_m3=E,cap_m3=caps[case],water_excess_m3=max(0,E-caps[case]),facility_power_violation_hours=int((v['P']>2550+1e-8).sum()),plant_violation_hours=int((~v['ok']).sum()),domain_flag_hours=int(v['domain'].sum()),cost=cost))
d=pd.DataFrame(rows);d.to_csv(R/'source_plan_eval.csv',index=False);print(d.to_string(index=False))
