"""Equal information benchmark: restrict both training and test to intersection of native temperature supports. No anchor leakage."""
from pathlib import Path
R=Path(__file__).resolve().parent
# Share model definitions only; do not rerun plotting.
exec(compile((R/'run.py').read_text().split('pr=[];sl=[];curve=[]')[0],str(R/'run.py'),'exec'))
rows=[];sec=[];coverage=[]
for name,ds in allpts.groupby('dataset'):
 ds=ds.reset_index(drop=True);flag=name in set(dry.dataset)
 # strict temperature intersection all core external + C3 records (native COP), not empirical rank.
 nv=native(ds.CHWS_C,ds.sink_C,np.ones(len(ds)),flag);m=np.logical_and.reduce([np.isfinite(v) for v in nv.values()]);sub=ds[m].copy();coverage.append([name,len(ds),len(sub),sub.CHWS_C.nunique(),sub.sink_C.nunique()])
 for kind in ['COP']+(['capacity_kW'] if ds.capacity_kW.notna().all() else []):
  for axis in ['CHWS_C','sink_C']:
   for v in sorted(sub[axis].unique())[1:-1]:
    tr=sub[sub[axis]!=v];te=sub[sub[axis]==v]
    for mod,p in fit_predict(tr,te.CHWS_C,te.sink_C,kind,flag).items():
     for i,z in zip(te.index,p):rows.append([name,kind,axis,v,i,mod,te.loc[i,kind],z])
   other='sink_C' if axis=='CHWS_C' else 'CHWS_C'
   for fix,gg in sub.groupby(other):
    gg=gg.sort_values(axis)
    for i,j in zip(gg.index[:-1],gg.index[1:]):
     te=sub.loc[[i,j]];tr=sub.drop([i,j]);dx=te[axis].iloc[1]-te[axis].iloc[0];act=(te[kind].iloc[1]-te[kind].iloc[0])/dx
     for mod,p in fit_predict(tr,te.CHWS_C,te.sink_C,kind,flag).items():sec.append([name,kind,axis,fix,i,j,mod,act,(p[1]-p[0])/dx])
pd.DataFrame(coverage,columns=['dataset','all_points','common_support_points','CHWS_levels','sink_levels']).to_csv(O/'strict_common_support.csv',index=False)
p=pd.DataFrame(rows,columns=['dataset','target','axis','held_level','point','model','actual','pred']);p.to_csv(O/'strict_common_predictions.csv',index=False)
s=pd.DataFrame(sec,columns=['dataset','target','axis','fixed','point1','point2','model','actual','pred']);s.to_csv(O/'strict_common_secants.csv',index=False)
res=[]
for (ds,k,mod),g in p.groupby(['dataset','target','model']):
 h=g.dropna(subset='pred');e=h.pred-h.actual;res.append([ds,k,mod,len(h),len(g),100*abs(e).sum()/h.actual.abs().sum() if len(h) else np.nan,np.sqrt(np.mean(e*e)),100*e.sum()/h.actual.abs().sum() if len(h) else np.nan])
pd.DataFrame(res,columns=['dataset','target','model','n','eligible','WAPE_pct','RMSE','bias_pct']).to_csv(O/'strict_common_metrics.csv',index=False)
res=[]
for (ds,k,axis,mod),g in s.groupby(['dataset','target','axis','model']):
 h=g.dropna(subset='pred');e=h.pred-h.actual;scale=np.sqrt(np.mean(h.actual**2));tol=.02*scale;sg=lambda x:np.where(abs(x)<=tol,0,np.sign(x));res.append([ds,k,axis,mod,len(h),len(g),np.mean(abs(e)),100*np.sqrt(np.mean(e**2))/scale if scale>0 else np.nan,100*np.mean(sg(h.actual)==sg(h.pred)) if len(h) else np.nan])
pd.DataFrame(res,columns=['dataset','target','axis','model','n','eligible','MAE','NRMSE_pct','sign_pct']).to_csv(O/'strict_common_sensitivity_metrics.csv',index=False)
print(pd.read_csv(O/'strict_common_support.csv').to_string(index=False));print(pd.read_csv(O/'strict_common_metrics.csv').query('target=="COP" and model in ["Fit 0","Fit 1","Fit 2","Fit 3","C4 local map","C3 gain-fit","E+ McQuay gain-fit","COMNET screw gain-fit","COMNET scroll gain-fit","E+ York vanes gain-fit"]').pivot_table(index='dataset',columns='model',values='WAPE_pct').round(3).to_string())
