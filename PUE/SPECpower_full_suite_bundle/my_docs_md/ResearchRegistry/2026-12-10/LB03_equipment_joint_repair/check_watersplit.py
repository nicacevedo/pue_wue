"""Run byte-identical native WaterSplit cooling module, compare prior adapter.
Source: pinned 504dd4b179de5f9f58345486487518ad56bc9480; native source blob 8d09419996b863e4609ea7d11a27c544dec6700a.
"""
import hashlib,sys,numpy as np,pandas as pd
from pathlib import Path
R=Path(__file__).parent;root=Path(sys.argv[1]);b=(R/'watersplit_native/hybrid_model.py').read_bytes();sha=hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest();assert sha=='8d09419996b863e4609ea7d11a27c544dec6700a',sha
sys.path.insert(0,str(R/'watersplit_native'));from hybrid_model import main_hybrid
sys.path.insert(0,str(root/'src'));import watersplit as ws
rows=[]
for x in pd.read_csv(root/'inputs/shared_weather.csv').itertuples():
 for s in np.linspace(0,1,21):
  for m in [1,2]:
   p,w=main_hybrid(float(x.wb),float(s),1000.,m);v=ws.hybrid(x.wb,s,1000.,m);rows.append(dict(case=x.case,hour=x.hour,wb=x.wb,share=s,method=m,native_PUE=p,native_WUE=w,adapter_PUE=float(v['P'])/1000,adapter_WUE=float(v['E'])/1000))
a=pd.DataFrame(rows);a['PUE_abs_error']=(a.native_PUE-a.adapter_PUE).abs();a['WUE_abs_error']=(a.native_WUE-a.adapter_WUE).abs();assert a.PUE_abs_error.max()<1e-11 and a.WUE_abs_error.max()<1e-11;a.to_csv(R/'watersplit_native_check.csv',index=False);print(len(a),a[['PUE_abs_error','WUE_abs_error']].max())
# Repeat the exact 21-choice allocation objective on the author's 48 available hourly records.
rows=[];grid=np.linspace(0,1,21)
for x in pd.read_csv(root/'inputs/watersplit_trace_excerpt.csv').itertuples():
 for m in (1,2):
  vals=np.array([main_hybrid(float(x.wb),float(s),1000.,m) for s in grid]);j=int(np.argmin(vals[:,0]*x.ewif+vals[:,1]))
  for name,s in [('dry',0.),('wet',1.),('half',.5),('dynamic',float(np.clip((25-x.wb)/20,0,1))),('WaterSplit-grid',float(grid[j]))]:
   p,w=main_hybrid(float(x.wb),s,1000.,m);ci=p*x.ewif+w;rows.append(dict(region=x.region,index=x.index,method=m,policy=name,wet_share=s,PUE=p,WUE=w,water_intensity=ci,IT_kWh_per_400L=400/ci))
b=pd.DataFrame(rows);ref=pd.read_csv(root/'results/watersplit_native_replay.csv');keys=['region','index','method','policy'];a=b.merge(ref,on=keys,suffixes=('_native','_prior'),validate='one_to_one');assert len(a)==480
for c in ['wet_share','PUE','WUE','water_intensity','IT_kWh_per_400L']:
 a[c+'_abs_error']=(a[c+'_native']-a[c+'_prior']).abs();assert a[c+'_abs_error'].max()<1e-10
b.to_csv(R/'watersplit_native_allocator.csv',index=False);print('allocator',len(a),a.filter(like='abs_error').max().to_dict())
