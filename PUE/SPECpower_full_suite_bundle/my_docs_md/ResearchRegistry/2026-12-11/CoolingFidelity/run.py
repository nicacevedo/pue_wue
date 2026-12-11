"""Matched catalog predictive and secant fidelity; repository 52f50b7. Run python run.py. No field-validation claims."""
from pathlib import Path
import numpy as np,pandas as pd, matplotlib.pyplot as plt
from scipy.interpolate import LinearNDInterpolator, RegularGridInterpolator, interp1d
from scipy.optimize import nnls, least_squares
import warnings
warnings.filterwarnings('ignore',category=RuntimeWarning)
R=Path(__file__).parent; O=R/'results'; P=R/'plots'; O.mkdir(exist_ok=True);P.mkdir(exist_ok=True)
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':125,'savefig.dpi':150})
dry=pd.read_csv(R/'inputs/dry_catalog.csv').rename(columns={'DB_C':'sink_C'}); wet=pd.read_csv(R/'inputs/wet_catalog.csv'); z=pd.read_csv(R/'inputs/zhang.csv').assign(dataset='Zhang_York',PLR=1,capacity_kW=np.nan,input_kW=np.nan,provenance='published COP map')
allpts=pd.concat([dry,wet,z],ignore_index=True);allpts.to_csv(O/'all_catalog_points.csv',index=False)
# Native C3 coefficient arrays from canonical; E+ records/COMNET from committed specification. Raw C or F as indicated.
aircap=(1.0433825,.0407073,.0004506,-.0041514,-.0000886,-.0003467); aire=(.5961915,-.0099496,.0007888,.0004506,.0004875,-.0007623); airg=(.141,.655,.203)
wcap=(.4007341,.001148568,.0001049504,.05574667,-.001646131,.0013232); we=(.6287646,-.03024605,.0006137016,.01805826,.0001640653,-.0001113802); wg=(.09299787,.3244475,.5818753)
vca=(.1785912,-.05900023,-.0005946963,.09297889,-.002841024,.004974221); ve=(.524511,-.02850126,.000803472,.01893133,.0001151629,-.00009340642); vg=(.2619878,.2393605,.4988306)
com=[('COMNET scroll',(.99006553,-.00584144,.00016454,-.00661136,.00016808,-.00022501),(.06369119,.58488832,.35280274),(.40070684,.01861548,.00007199,.00177296,-.00002014,-.00008273)),('COMNET reciprocating',(.66534403,-.01383821,.00014736,.00712808,.00004571,-.00010326),(.11443742,.54593340,.34229861),(.57617295,.02063133,.00007769,-.00351183,.00000312,-.00007865)),('COMNET screw',(.13545636,.02292946,-.00016107,-.00235396,.00012991,-.00018685),(.03648722,.73474298,.21994748),(-.09464899,.03834070,-.00009205,.00378007,-.00001375,-.00015464))]
ep=[('E+ McQuay',2.67,(.7096127963,-.0195088672,.0006095844,.0026697339,.0003311083,-.0004551415),(0,1,0),(.9425959488,.0471425373,.0000863539,-.0040432836,-.0000207249,-.0003989552),(5.56,10),(23.89,46.11),(.7193,1.3343),(.8731,1.2164)),('E+ York',2.9,(-.5031197853,.0419759636,-.0008110133,.0556014617,-.0002121322,-.0016587157),(0,1,0),(-.4444262475,.1047270584,-.0021697935,.0769278202,-.0011992838,-.0014306494),(4.44,10),(23.89,51.67),(.6711,1.5625),(.4091,1.2338)),('E+ Trane',2.96,(.609429307,-.0010745365,-.0000580474,-.0003768051,.0004576827,-.0005942491),(.0546,.7604,.1871),(1.0020652868,.0290829382,.0004981323,.0009088235,-.0001680612,-.0001752731),(5.56,10),(4.44,46.11),(.5449,1.4201),(.8316,1.3367))]
def bi(a,s,t):return a[0]+a[1]*s+a[2]*s*s+a[3]*t+a[4]*t*t+a[5]*s*t
def g(a,r):return a[0]+a[1]*r+a[2]*r*r
def native(s,t,r,dry,kind='COP',strict=True):
 s,t,r=np.broadcast_arrays(np.asarray(s,float),np.asarray(t,float),np.asarray(r,float));one=np.ones_like(s);ret={}; ref=2.9 if dry else 6.1; td=35 if dry else 29.44
 a,e,f,xb,tb,lo=(aircap,aire,airg,(5,10),(12.7,51.67),.25) if dry else (wcap,we,wg,(4.44,8.89),(12.78,35),.1)
 def mask(v,xb,tb):return np.where((s>=xb[0])&(s<=xb[1])&(t>=tb[0])&(t<=tb[1]),v,np.nan) if strict else v
 if kind=='COP':
  U=s+271.15;V=np.maximum(t+(12 if dry else 7),25)+273.15; ret['C1']=ref*one;ret['C2']=ref*(U/(V-U))/((4.7+273.15)/((47 if dry else 37)-4.7))
  rr=np.maximum(r,lo); ret['C3']=mask(ref*bi(e,6.67,td)*g(f,1)*rr/(bi(e,s,np.clip(t,*tb))*g(f,rr)),xb,tb)
 else:
  ret['C1']=one;ret['C2']=one;ret['C3 legacy CAPFT']=mask(bi(a,s,np.clip(t,*tb))/bi(a,s,td),xb,tb);ret['C3 fixed-anchor CAPFT']=mask(bi(a,s,np.clip(t,*tb))/bi(a,6.67,td),xb,tb)
 if dry:
  for n,e,f,a in com:
   x=s*1.8+32;y=t*1.8+32
   v=ref*bi(e,6.67*1.8+32,95)*g(f,1)*r/(bi(e,x,y)*g(f,r)) if kind=='COP' else bi(a,x,y)
   ret[n]=mask(v,(4.444444,12.222223),(4.444444,46.111112))
  for n,c,e,f,a,xb,tb,eb,ab in ep:
   v=c*r/(np.clip(bi(e,s,t),*eb)*g(f,r)) if kind=='COP' else np.clip(bi(a,s,t),*ab)
   ret[n]=mask(v,xb,tb)
 else:
  rr=np.maximum(r,.1);ret['E+ York vanes']=mask(6.1*bi(ve,6.67,td)*g(vg,1)*rr/(bi(ve,s,t)*g(vg,rr)) if kind=='COP' else bi(vca,s,t)/bi(vca,6.67,td),(4.44,8.89),(12.78,35))
 return {k:np.where(v>0,v,np.nan) for k,v in ret.items()}
def conditional(s,t,r):
 v=t+2; a=.89*np.maximum(1.5,2.5+.002*v*v-4.5*r*r+3.5*r-.15*v+.1*r*v);q=510*r;b=-2.93493+.01208*q+.43867*s+.2507*t-4.56714e-6*q*q-.00891*s*s+.00182*t*t+7.81349e-4*q*s-5.40143e-4*q*t-.02117*s*t
 return {'WaterSplit (conditional WB=DB-8)':a,'Wang (nominal 510 kW)':np.where((t>=5)&(t<=35)&(b>0),b,np.nan)}
def design(s,t,d):
 s=(np.asarray(s)-7)/10;t=(np.asarray(t)-30)/10;return np.stack([s**i*t**j for i in range(d+1) for j in range(d+1-i)],axis=-1)
def fit_predict(train,s,t,kind,dry,mode='full'):
 # fitted direct, inverse COP, capacity; train-only gain calibrates native curves. No data target leaks to native gains.
 y=train[kind].to_numpy(); sx=train.CHWS_C.to_numpy();tx=train.sink_C.to_numpy();s=np.asarray(s);t=np.asarray(t);out={}
 for d in range(4):
  X=design(sx,tx,d); Z=design(s,t,d)
  if len(y) and np.isfinite(y).all() and np.linalg.matrix_rank(X)==X.shape[-1]:
   out['Fit '+str(d)]=Z@np.linalg.lstsq(X,y,rcond=None)[0]
   if kind=='COP':out['Inverse COP fit '+str(d)]=1/(Z@np.linalg.lstsq(X,1/y,rcond=None)[0])
  else:
   out['Fit '+str(d)]=np.full(s.shape,np.nan)
   if kind=='COP':out['Inverse COP fit '+str(d)]=np.full(s.shape,np.nan)
 # map interpolation: regular grid if complete after held-out level; scattered only for pair holdout (inside hull).
 if len(train)>=3 and np.isfinite(y).all():
  try:
   if len(np.unique(sx))*len(np.unique(tx))==len(train):
    xg=np.unique(sx);tg=np.unique(tx)
    if min(len(xg),len(tg))>=2:
     if kind=='COP' and train.capacity_kW.notna().all():
      q=train.pivot(index='CHWS_C',columns='sink_C',values='capacity_kW').loc[xg,tg].values;p=train.pivot(index='CHWS_C',columns='sink_C',values='input_kW').loc[xg,tg].values
      out['C4 local map']=RegularGridInterpolator((xg,tg),q,bounds_error=False,fill_value=np.nan)(np.stack([s,t],-1))/RegularGridInterpolator((xg,tg),p,bounds_error=False,fill_value=np.nan)(np.stack([s,t],-1))
     else:
      zz=train.pivot(index='CHWS_C',columns='sink_C',values=kind).loc[xg,tg].values;out['C4 local map']=RegularGridInterpolator((xg,tg),zz,bounds_error=False,fill_value=np.nan)(np.stack([s,t],-1))
   else:
    if kind=='COP' and train.capacity_kW.notna().all():out['C4 local map']=LinearNDInterpolator(np.stack([sx,tx],-1),train.capacity_kW)(s,t)/LinearNDInterpolator(np.stack([sx,tx],-1),train.input_kW)(s,t)
    else:out['C4 local map']=LinearNDInterpolator(np.stack([sx,tx],-1),y)(s,t)
  except Exception:pass
 raw=native(s,t,np.ones_like(s),dry,kind); tr=native(sx,tx,np.ones_like(sx),dry,kind)
 for n,p in raw.items():
  if kind=='COP':out[n+' native']=p
  v=tr[n];m=np.isfinite(v)&np.isfinite(y)
  if m.any():out[n+' gain-fit']=p*np.dot(v[m],y[m])/np.dot(v[m],v[m])
  else:out[n+' gain-fit']=np.full(s.shape,np.nan)
 return {k:np.where(np.isfinite(v)&(v>0),v,np.nan) for k,v in out.items()}
pr=[];sl=[];curve=[]
for name,ds in allpts.groupby('dataset',sort=False):
 ds=ds.reset_index(drop=True);dryflag=name in set(dry.dataset); kinds=['COP']+(['capacity_kW'] if ds.capacity_kW.notna().all() else [])
 xs=np.sort(ds.CHWS_C.unique());ts=np.sort(ds.sink_C.unique());
 for kind in kinds:
  for axis,levels in [('CHWS_C',xs),('sink_C',ts)]:
   for val in levels[1:-1]:
    m=ds[axis]==val;train=ds[~m]; test=ds[m]
    for model,p in fit_predict(train,test.CHWS_C,test.sink_C,kind,dryflag).items():
     for (idx,row),v in zip(test.iterrows(),p):pr.append([name,kind,axis,val,idx,model,row[kind],v,row.capacity_kW,row.input_kW])
   # adjacent paired slopes. Hold out BOTH endpoints, no derivative target leakage. Different split from above.
   other='sink_C' if axis=='CHWS_C' else 'CHWS_C'
   for fix,group in ds.groupby(other):
    group=group.sort_values(axis)
    for a,b in zip(group.index[:-1],group.index[1:]):
     test=ds.loc[[a,b]];train=ds.drop([a,b]);dx=test[axis].iloc[1]-test[axis].iloc[0];actual=(test[kind].iloc[1]-test[kind].iloc[0])/dx
     for model,p in fit_predict(train,test.CHWS_C,test.sink_C,kind,dryflag).items():
      sl.append([name,kind,axis,fix,test[axis].iloc[0],test[axis].iloc[1],model,actual,(p[1]-p[0])/dx])
  # Plot entire-data fit as descriptive only; measured knots at representative fixed conditions; no extrap beyond catalog range.
  ref_s=xs[np.argmin(abs(xs-7))] if dryflag or name!='Zhang_York' else xs[np.argmin(abs(xs-12))];ref_t=ts[np.argmin(abs(ts-(35 if dryflag else 30)))];
  for axis,levels,fixed in [('CHWS_C',xs,ref_t),('sink_C',ts,ref_s)]+([('sink_C_warm',ts,xs[np.argmin(abs(xs-12))])] if 12 in xs and ref_s!=12 else []):
   grid=np.linspace(levels.min(),levels.max(),151);sx=grid if axis=='CHWS_C' else np.full_like(grid,fixed);tx=np.full_like(grid,fixed) if axis=='CHWS_C' else grid
   preds=fit_predict(ds,sx,tx,kind,dryflag);obs=ds[ds['sink_C' if axis=='CHWS_C' else 'CHWS_C']==fixed];axfield='CHWS_C' if axis=='CHWS_C' else 'sink_C'
   for typ in ['ours','literature']:
    fig,ax=plt.subplots(figsize=(8,5)); selected={k:v for k,v in preds.items() if ((k.startswith(('Fit ','Inverse','C4','C1','C2','C3')))==(typ=='ours')) and not k.endswith('native')}
    if typ=='ours':selected={k:v for k,v in selected.items() if not k.startswith('Inverse') or kind=='COP' and k[-1] in '12'}
    for k,v in selected.items():
     if np.isfinite(v).any():ax.plot(grid,v,lw=1.3,label=k)
    if typ=='literature' and kind=='COP' and dryflag:
     for k,v in conditional(sx,tx,np.ones_like(sx)).items():ax.plot(grid,v,':',lw=1.2,label=k+' (unscored)')
    ax.scatter(obs[axfield],obs[kind],s=28,facecolors='white',edgecolors='black',zorder=20,label='Catalog ratings')
    ax.set(xlabel='CHWS (°C)' if axis=='CHWS_C' else ('Outdoor DB (°C)' if dryflag else 'Entering condenser water (°C)'),ylabel='COP (kW/kW)' if kind=='COP' else 'Available cooling (kW)',title=f'{name} | {kind} | '+('fixed sink' if axis=='CHWS_C' else 'fixed CHWS')+f' {fixed:g}°C');ax.grid(alpha=.18);ax.legend(fontsize=7,ncol=2,loc='upper center',bbox_to_anchor=(.5,-.16),frameon=False);fig.tight_layout();fig.savefig(P/f'{name}_{kind}_{axis}_{typ}.png');plt.close(fig)
   for k,v in preds.items():
    for x,y,w in zip(sx,tx,v):curve.append([name,kind,axis,fixed,x,y,k,w])
 # native PLR shape panel only; no observed intermediate PLR except Zhang separate curve
 ref_s=xs[np.argmin(abs(xs-7))];ref_t=ts[np.argmin(abs(ts-(35 if dryflag else 30)))];a=ds[(ds.CHWS_C==ref_s)&(ds.sink_C==ref_t)].iloc[0].COP
 rr=np.linspace(.25,1,151);n=native(np.full_like(rr,ref_s),np.full_like(rr,ref_t),rr,dryflag,'COP');fig,ax=plt.subplots(figsize=(8,5))
 for k,v in n.items():
  if np.isfinite(v[-1]):ax.plot(rr,v*a/v[-1],lw=1.4,label=k)
 if dryflag:
  for k,v in conditional(np.full_like(rr,ref_s),np.full_like(rr,ref_t),rr).items():
   if np.isfinite(v[-1]):ax.plot(rr,v*a/v[-1],':',lw=1,label=k+' (conditional)')
 ax.scatter([1],[a],facecolor='white',edgecolor='black',zorder=10,label='Full-load rating only');ax.set(xlabel='Available capacity PLR (Wang nominal)',ylabel='COP (kW/kW)',title=f'{name} | PLR hypotheses (not validated), {ref_s:g}/{ref_t:g}°C');ax.grid(alpha=.18);ax.legend(fontsize=7,ncol=2,loc='upper center',bbox_to_anchor=(.5,-.16),frameon=False);fig.tight_layout();fig.savefig(P/f'{name}_PLR_unvalidated.png');plt.close(fig)
# preserve individual predictions and slope comparisons; compute matched pairwise coverage and own model common core
pred=pd.DataFrame(pr,columns=['dataset','target','axis','held_level','point','model','actual','pred','observed_Q','observed_P']);pred.to_csv(O/'heldout_predictions.csv',index=False)
slope=pd.DataFrame(sl,columns=['dataset','target','axis','fixed','low','high','model','actual','pred']);slope.to_csv(O/'heldout_secants.csv',index=False);pd.DataFrame(curve,columns=['dataset','target','axis','fixed','CHWS_C','sink_C','model','pred']).to_csv(O/'curve_values.csv',index=False)
def stats(g):
 m=np.isfinite(g.pred);a=g.actual[m];p=g.pred[m];e=p-a
 return pd.Series({'n':len(a),'eligible':len(g),'coverage_pct':100*m.mean(),'WAPE_pct':100*abs(e).sum()/abs(a).sum() if abs(a).sum()>0 else np.nan,'RMSE':np.sqrt(np.mean(e**2)),'bias_pct':100*e.sum()/abs(a).sum() if abs(a).sum()>0 else np.nan,'MAE':abs(e).mean()})
def slope_stats(g):
 m=np.isfinite(g.pred);a=g.actual[m];p=g.pred[m];e=p-a;scale=np.sqrt(np.mean(a*a));tol=.02*scale;ns=lambda x:np.where(abs(x)<=tol,0,np.sign(x));return pd.Series({'n':len(a),'eligible':len(g),'coverage_pct':100*m.mean(),'MAE':abs(e).mean(),'NRMSE_pct':100*np.sqrt(np.mean(e**2))/scale if scale>0 else np.nan,'sign_agreement_pct':100*np.mean(ns(a)==ns(p)) if len(a) else np.nan,'pearson':np.corrcoef(a,p)[0,1] if len(a)>2 and a.std()>1e-12 and p.std()>1e-12 else np.nan,'sign_tolerance':tol})
keys=['dataset','target','model'];pred.groupby(keys,sort=False).apply(stats).to_csv(O/'prediction_metrics.csv');slope.groupby(keys+['axis'],sort=False).apply(slope_stats).to_csv(O/'sensitivity_metrics.csv')
# compare native vs calibrated vs fitted on a COMMON strict domain for each dataset; skip models with zero support.
for frame,ids,func,fn in [(pred,['axis','held_level','point'],stats,'prediction_common'),(slope,['axis','fixed','low','high'],slope_stats,'sensitivity_common')]:
 res=[]
 for (ds,tar),g0 in frame.groupby(['dataset','target']):
  for axis,g1 in ([(None,g0)] if frame is pred else g0.groupby('axis')):
   wide=g1.pivot(index=ids,columns='model',values='pred');eligible=[c for c in wide if wide[c].notna().any()];core=[c for c in eligible if c.startswith(('Fit ','C1','C2','C3','C4','COMNET','E+')) and not c.endswith('native')];
   # all fitted and literature with at least one eligible; full intersection may be empty -> report zero, never rank unsupported.
   valid=wide[core].notna().all(axis=1) if core else pd.Series(False,index=wide.index)
   keep=wide.index[valid]; h=g1.set_index(ids).loc[keep].reset_index() if len(keep) else g1.iloc[:0]
   for mod,gg in h.groupby('model'):
    v=func(gg);res.append(dict(dataset=ds,target=tar,axis=axis,model=mod,**v.to_dict()))
 pd.DataFrame(res).to_csv(O/(fn+'.csv'),index=False)
# Conditional power from measured Q: no new capacity inference. Same held-out COP predictions.
h=pred[(pred.target=='COP')&pred.observed_P.notna()].copy();h['actual']=h.observed_P;h['pred']=h.observed_Q/h.pred;h.groupby(['dataset','model']).apply(stats).to_csv(O/'conditional_power_metrics.csv')
print('catalog points',len(allpts),'predictions',len(pred),'secants',len(slope),'plots',len(list(P.glob('*.png'))))
