"""Compare cooling models on identical P3-W0-C3 tower-only decisions."""
from pathlib import Path
import sys
import numpy as np,pandas as pd
sys.path.insert(0,str(Path.cwd()))
source=Path('cooling_sim.py').read_text().split('if "--sweep" in sys.argv:')[0]
rows=[]
for real in (False,True):
 sys.argv=['compare','--tower-only']+(['--real'] if real else [])
 e={'__name__':'compare'};exec(compile(source,'cooling_sim.py','exec'),e)
 path='Sim_figs/test/tower_only/cooling_sim_hourly.csv' if real else 'Sim_figs/tower_only/cooling_sim_hourly.csv'
 data=pd.read_csv(path);data=data[data.combo=='P3-W0-C3']
 for day,df in data.groupby('day',sort=False):
  df=df.sort_values('hour');tdb,twb=e['use'](day);x=df.x.to_numpy();g=df.train.to_numpy();s=df.tower_share.to_numpy();mode=df.tower_app.to_numpy()
  a=e['flows'](x,g,s,3,0,2,tdb,twb,mode=mode);b=e['flows'](x,g,s,3,0,3,tdb,twb,mode=mode)
  rows.append(dict(day=day,E_diff_pct=100*(a['P_fac'].sum()/b['P_fac'].sum()-1),water_diff_pct=100*(a['V_cons'].sum()/b['V_cons'].sum()-1),hours_c2_infeasible=int((~a['ok']).sum()),hours_c3_infeasible=int((~b['ok']).sum()),saved_ref_E_diff_pct=100*(b['P_fac'].sum()/df.P_fac.sum()-1),saved_ref_water_diff_pct=100*(b['V_cons'].sum()/df.V_cons.sum()-1),hx_hours=int((mode>0).sum())))
r=pd.DataFrame(rows);r.to_csv('analysis_plots/c2_c3_fixed_decisions.csv',index=False);print(r.round(4).to_string(index=False));print('max absolute energy/water',r.E_diff_pct.abs().max(),r.water_diff_pct.abs().max())
s=pd.read_csv('Sim_figs/test/sweep.csv');z=s[s.combo=='P3-W0-C2'];print('sweep',len(z),'unsolved',sum(~z.solved),'infeasible',sum(z.solved & ~z.feasible),'max regret',z.regret_pct.max());print('fixed mode columns:',[c for c in z if 'fixed' in c])
