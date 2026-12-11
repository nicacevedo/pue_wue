from pathlib import Path
import numpy as np,pandas as pd,matplotlib.pyplot as plt
R=Path(__file__).parent;O=R/'results';P=R/'plots';plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':150})
# Hypothetical boundary stress, not operational replay or probabilities.
p=pd.read_csv(O/'heldout_predictions.csv');p=p[p.target=='capacity_kW'];r=[]
for (ds,mod),g in p.groupby(['dataset','model']):
 v=g.dropna(subset='pred');a=v.actual;b=v.pred;r.append([ds,mod,len(v),len(g),100*np.mean(b>=1.05*a) if len(v) else np.nan,100*np.mean(b<.95*a) if len(v) else np.nan])
pd.DataFrame(r,columns=['dataset','model','n','eligible','false_feasible_pct_at_105pct_true_capacity','false_infeasible_pct_at_95pct_true_capacity']).to_csv(O/'capacity_boundary_stress.csv',index=False)
# Existing predicted values for the two nearly matched dry states from entirely held-out date; descriptive D secant only.
a=pd.read_csv(O/'solhycool_observed_boundaries.csv');a=a[(a.fan==100)&(abs(a.flow-14)<.1)].sort_values('D');s=pd.read_csv(O/'solhycool_capacity_predictions.csv');rows=[]
if len(a)==2:
 x=a.D.values;y=a.Q.values;dx=x[1]-x[0]
 for name,g in s[s.row.isin(a.row)].groupby('model'):
  pred=g.set_index('row').loc[a.row,'pred_Q'].values;rows.append([name,dx,(y[1]-y[0])/dx,(pred[1]-pred[0])/dx])
pd.DataFrame(rows,columns=['model','D_interval_K','observed_D_secant_kW_per_K','predicted_along_two_actual_states_secant']).to_csv(O/'solhycool_near_matched_secant.csv',index=False)
# Plot all native literature curves separately from train-gain fits; no extrapolation. Same representative fixed knots.
cur=pd.read_csv(O/'curve_values.csv');obs=pd.read_csv(O/'all_catalog_points.csv')
for (ds,axis,fix),g in cur[(cur.target=='COP') & cur.model.str.endswith('native')].groupby(['dataset','axis','fixed']):
 fig,ax=plt.subplots(figsize=(8,5));col='CHWS_C' if axis=='CHWS_C' else 'sink_C';fixcol='sink_C' if axis=='CHWS_C' else 'CHWS_C'
 for n,h in g.groupby('model'):
  if h.pred.notna().any():ax.plot(h[col],h.pred,label=n,lw=1.4)
 h=obs[(obs.dataset==ds)&(obs[fixcol]==fix)];ax.scatter(h[col],h.COP,facecolors='white',edgecolors='black',s=32,label='Catalog ratings',zorder=12);ax.set(xlabel='CHWS (°C)' if col=='CHWS_C' else ('Outdoor DB (°C)' if ds in ['TICA','Trane','Daikin'] else 'Entering condenser water (°C)'),ylabel='COP (kW/kW)',title=f'{ds} | native ratings | fixed '+('sink' if col=='CHWS_C' else 'CHWS')+f' {fix:g}°C');ax.grid(alpha=.18);ax.legend(fontsize=8,ncol=2,loc='upper center',bbox_to_anchor=(.5,-.16),frameon=False);fig.tight_layout();fig.savefig(P/f'{ds}_COP_{axis}_native.png');plt.close(fig)
# Print audit totals and inspect coverage.
print(pd.read_csv(O/'capacity_boundary_stress.csv').query('model in ["Fit 0","Fit 1","Fit 2","Fit 3","C4 local map"]').groupby('model').apply(lambda g:pd.Series({'n':g.n.sum(),'false_feasible_pct':np.average(g.fillna(0).false_feasible_pct_at_105pct_true_capacity,weights=g.n),'false_infeasible_pct':np.average(g.fillna(0).false_infeasible_pct_at_95pct_true_capacity,weights=g.n)})).to_string())
print(pd.read_csv(O/'solhycool_near_matched_secant.csv').to_string(index=False))
