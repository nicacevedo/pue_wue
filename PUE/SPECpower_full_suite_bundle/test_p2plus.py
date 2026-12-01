"""Compare P2 and P2+ constraints with the existing held-out power tests."""
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import lsq_linear
from collections import Counter

def fit(q,p,model):
 q=np.asarray(q); p=np.asarray(p); v=np.maximum(q-.1,0)
 if model=='P3':
  A=np.column_stack((np.ones(len(q)),np.minimum(q,.1),v-v*v/.9,v*v/1.8))
  r=lsq_linear(A,p,bounds=([-np.inf,0,0,0],np.inf),tol=1e-11)
  return lambda z: r.x[0]+r.x[1]*np.minimum(z,.1)+r.x[2]*(np.maximum(z-.1,0)-np.maximum(z-.1,0)**2/.9)+r.x[3]*np.maximum(z-.1,0)**2/1.8
 A=np.column_stack((np.ones(len(q)),q-q*q/2,q*q/2))
 r=lsq_linear(A,p,bounds=([0 if model=='P2+' else -np.inf,0,0],np.inf),tol=1e-11)
 return lambda z:r.x[0]+r.x[1]*(z-z*z/2)+r.x[2]*z*z/2

models=['P2','P2+','P3']; rows=[]; active=Counter()
def compare(q,p,train,test,group,kind):
 preds={m:fit(q[train],p[train],m)(q[test]) for m in models}
 for m in models: rows.append(dict(dataset=kind,group=group,model=m,wape=100*np.abs(preds[m]-p[test]).sum()/p[test].sum()))
 active[kind]+=int(np.max(np.abs(preds['P2']-preds['P2+']))>1e-5)
V=pd.read_csv('E2_analysis_output/E2_validated_input.csv');V=V[V.groupby('result_id').target_pct.transform('size')==11]
for rid,g in V.groupby('result_id'):
 g=g.sort_values('target_pct');q=g.target_pct.to_numpy(float)/100;p=g.power_W.to_numpy(float)
 if p[-1]<=p[0]:continue
 train=g.target_pct.isin([0,10,30,50,70,90,100]).to_numpy();compare(q,p,train,~train,g.hardware_group.iloc[0]+'|'+g.split.iloc[0],'CPU')
raw=pd.concat([pd.read_csv(f).assign(gpu=f.stem.split('_')[-1]) for f in sorted(Path('external_gpu_power_benchmark/aggregation_results').glob('*.csv'))],ignore_index=True)
d=raw[raw.model_name!='baseline'].copy();key=['gpu','model_name','dtype','context_window','cooldown_seconds','warmup_iterations'];d['q']=d.mfu_percentage_mean/d.groupby(key).mfu_percentage_mean.transform('max')
for k,g in d.groupby(key):
 g=g.sort_values('q');q=g.q.to_numpy();p=g.power_draw_watts_mean.to_numpy()
 if len(q)!=7:continue
 # Existing benchmark evaluates five separate held-out batch sizes together.
 preds={m:[] for m in models}
 for i in range(1,6):
  train=np.arange(7)!=i
  for m in models:preds[m].append(fit(q[train],p[train],m)(q[i:i+1])[0])
 for m in models:rows.append(dict(dataset='GPU',group=k[0],model=m,wape=100*np.abs(np.array(preds[m])-p[1:6]).sum()/p[1:6].sum()))
 active['GPU']+=int(np.max(np.abs(np.array(preds['P2'])-np.array(preds['P2+'])))>1e-5)
r=pd.DataFrame(rows)
for ds in ['CPU','GPU']:
 z=r[r.dataset==ds].groupby(['group','model']).wape.median().groupby('model').median();print(ds,z.round(4).to_dict(),'changed groups/sweeps:',active[ds])
r.to_csv('Power_Models_figs/p2plus_prediction_test.csv',index=False)
# Existing simulation coefficients are already feasible for both constraints.
source=Path('cooling_sim.py').read_text().split('if "--sweep" in sys.argv:')[0]
# Inspect only hardware constants, avoiding simulation side effects.
ns={};exec(source[source.index('CPU = '):source.index('HOST = ')],ns)
for group in ['CPU','GPU_INF','GPU_TR']:
 for name,vals in ns[group].items():
  c=vals[3] if group=='CPU' else vals[4];a,b,k=c
  assert a>=0 and b>=0 and b+2*k>=0,(name,c)
print('All nine simulation P2 curves satisfy both constraints; applying them to those coefficients leaves P2+ identical to P2.')
sweep=pd.read_csv('Sim_figs/test/sweep.csv');p2=sweep[sweep.combo=='P2-W0-C3'];print('NYC sweep P2 and P2+ (identical curves):',len(p2),'scenarios; infeasible:',int((p2.solved & ~p2.feasible).sum()),'no plan:',int((~p2.solved).sum()))
p3=sweep[sweep.combo=='P3-W0-C3'];print('NYC sweep P3:',len(p3),'scenarios; infeasible:',int((p3.solved & ~p3.feasible).sum()),'no plan:',int((~p3.solved).sum()))
