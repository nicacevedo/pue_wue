"""Decompose independently optimized tower-only C2 versus C3 outcomes."""
from pathlib import Path
import sys
import numpy as np,pandas as pd
sys.path.insert(0,str(Path.cwd()))
source=Path('cooling_sim.py').read_text().split('if "--sweep" in sys.argv:')[0]
rows=[]
for real in (False,True):
 sys.argv=['compare','--tower-only']+(['--real'] if real else [])
 env={'__name__':'compare'};exec(compile(source,'cooling_sim.py','exec'),env)
 data=pd.read_csv('Sim_figs/test/tower_only/cooling_sim_hourly.csv' if real else 'Sim_figs/tower_only/cooling_sim_hourly.csv')
 for day in data.day.unique():
  tdb,twb=env['use'](day);result={}
  for scenario,combo,mc in [('c2_on_c2','P3-W0-C2',2),('c3_on_c2','P3-W0-C2',3),('c3_on_c3','P3-W0-C3',3)]:
   d=data[(data.day==day)&(data.combo==combo)].sort_values('hour');x=d.x.to_numpy();g=d.train.to_numpy();s=d.tower_share.to_numpy();mode=d.tower_app.to_numpy()
   f=env['flows'](x,g,s,3,0,mc,tdb,twb,mode=mode)
   result[scenario]=dict(E=f['P_fac'].sum()/1000,W=f['V_cons'].sum(),cost=f['cost'].sum(),invalid=int((~f['ok'] | (f['P_fac']>env['P_DC_MAX']+1e-6)).sum()),mode_unavailable=int(((mode>0)&(f['f_hx']<=1e-9)).sum()),saved_delta=float(np.max(np.abs(f['P_fac']-d.P_fac))) if scenario!='c3_on_c2' else np.nan)
  row={'day':day}
  for scenario,vals in result.items():
   for k,v in vals.items():row[scenario+'_'+k]=v
  for k in ['E','W','cost']:
   p=result['c2_on_c2'][k];r=result['c3_on_c2'][k];base=result['c3_on_c3'][k]
   row[k+'_model_pct']=100*(p-r)/r;row[k+'_decision_pct']=100*(r-base)/base;row[k+'_original_pct']=100*(p-base)/base
  rows.append(row)
r=pd.DataFrame(rows);r.to_csv('analysis_plots/c2_c3_decomposition.csv',index=False)
print(r[['day','E_model_pct','E_decision_pct','E_original_pct','W_model_pct','W_decision_pct','W_original_pct','cost_model_pct','cost_decision_pct','c3_on_c2_invalid','c3_on_c2_mode_unavailable','c2_on_c2_saved_delta','c3_on_c3_saved_delta']].round(4).to_string(index=False))
print('maxima (%)',r[['E_model_pct','E_decision_pct','E_original_pct','W_model_pct','W_decision_pct','W_original_pct','cost_model_pct','cost_decision_pct']].abs().max().round(4).to_dict())
