"""Reproduce one NYC sweep case and rescore each schedule with P3."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
sys.argv=['diagnostic','--real']
source=Path('cooling_sim.py').read_text().split('if "--sweep" in sys.argv:')[0]
e={'__name__':'diagnostic'};exec(compile(source,'cooling_sim.py','exec'),e)
import numpy as np, pandas as pd
import matplotlib.pyplot as plt

e['design'](.75);e['DAYS'].update(e['real_days'](.06));tdb,twb=e['use']('2024-05-15')
fig,axes=plt.subplots(3,2,figsize=(12,10),sharex=True);rows=[]
for col,(model,label) in enumerate([(1,'P1'),(2,'P2')]):
 x,g,s=e['solve'](model,0,3,tdb,twb); predicted=e['flows'](x,g,s,model,0,3,tdb,twb);ref=e['flows'](x,g,s,3,0,3,tdb,twb);hr=np.arange(24)
 for j,(field,cap,title) in enumerate([('Q_wet',e['CAPS']['tower'],'Wet cooling load / capacity'),('Q_dry',e['CAPS']['air'],'Dry cooling load / capacity'),('Q_rej',e['CAP_REJ'],'Tower heat rejection / capacity')]):
  ax=axes[j,col];ax.plot(hr,100*predicted[field]/cap,label=label+' prediction',color='#2474ac');ax.plot(hr,100*ref[field]/cap,label='P3 rescoring',color='#d5652b');ax.axhline(100,color='black',ls='--',lw=1,label='Capacity');ax.fill_between(hr,100,100*ref[field]/cap,where=ref[field]>cap,color='#d5652b',alpha=.2,interpolate=True);ax.set_title(label+' schedule · '+title);ax.set_ylabel('% capacity');ax.grid(alpha=.2)
 for t in hr:
  rows.append(dict(model=label,hour=t,workload=x[t],training=g[t],wet_share=s[t],P_it_model=predicted['P_IT'][t],P_it_reference=ref['P_IT'][t],P_fac_model=predicted['P_fac'][t],P_fac_reference=ref['P_fac'][t],wet_model=predicted['Q_wet'][t],wet_reference=ref['Q_wet'][t],wet_capacity=e['CAPS']['tower'],dry_model=predicted['Q_dry'][t],dry_reference=ref['Q_dry'][t],dry_capacity=e['CAPS']['air'],tower_model=predicted['Q_rej'][t],tower_reference=ref['Q_rej'][t],tower_capacity=e['CAP_REJ'],reference_feasible=ref['ok'][t] and ref['P_fac'][t]<=e['P_DC_MAX']+1e-6))
axes[0,0].legend(fontsize=8);axes[-1,0].set_xlabel('Hour of day');axes[-1,1].set_xlabel('Hour of day');fig.suptitle('Same schedule, model prediction vs P3 reference · NYC May 15, 2024\n75% wet capacity, $0.06/kWh delivery adder; modeled, not measured',fontsize=12);fig.tight_layout();fig.savefig('analysis_plots/p2_feasibility.png',dpi=160);pd.DataFrame(rows).to_csv('analysis_plots/p2_feasibility_hourly.csv',index=False)
for model,g in pd.DataFrame(rows).groupby('model'):
 print(model,'infeasible hours',(~g.reference_feasible).sum(),'wet over',sum(g.wet_reference>g.wet_capacity+1e-6),'dry over',sum(g.dry_reference>g.dry_capacity+1e-6),'tower over',sum(g.tower_reference>g.tower_capacity+1e-6),'mean IT difference kW',round((g.P_it_model-g.P_it_reference).mean(),1))
print('Saved plot and hourly data')
