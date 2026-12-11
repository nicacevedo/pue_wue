from pathlib import Path
import numpy as np,pandas as pd,matplotlib.pyplot as plt
from scipy.optimize import lsq_linear,least_squares,nnls
from scipy.interpolate import interp1d
R=Path(__file__).parent;O=R/'results';P=R/'plots';plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':150})
def score(a,p):
 a=np.asarray(a);p=np.asarray(p);m=np.isfinite(p)&np.isfinite(a);a=a[m];p=p[m];e=p-a
 return [len(a),100*sum(abs(e))/sum(abs(a)) if len(a) and sum(abs(a)) else np.nan,np.sqrt(np.mean(e*e)),np.mean(e)]
def plot(title,xlab,ylab,x,models,ox,oy,path,lab='Reference observations'):
 fig,ax=plt.subplots(figsize=(8,5));
 for n,v in models.items():
  if np.isfinite(v).any():ax.plot(x,v,lw=1.4,label=n)
 
 if 'EIR_assumption' in path:ax.set_yscale('log')
 ax.scatter(ox,oy,facecolors='white',edgecolors='black',s=33,zorder=12,label=lab);ax.set(title=title,xlabel=xlab,ylabel=ylab);ax.grid(alpha=.18);ax.legend(fontsize=8,ncol=2,loc='upper center',bbox_to_anchor=(.5,-.16),frameon=False);fig.tight_layout();fig.savefig(P/path);plt.close(fig)
# Zhang: separate published PLR power fraction. relative COP r/G. This is not a joint temp-load measurement.
z=pd.read_csv(R/'inputs/zhang_plr.csv');r=z.PLR.values;p=z.full_power_fraction.values;c=r/p
wg=(.09299787,.3244475,.5818753);vg=(.2619878,.2393605,.4988306)
def plr_models(tr,rr):
 rr=np.asarray(rr);rt=r[tr];ct=c[tr];pt=p[tr];out={'C1/C2 constant':np.ones_like(rr)}
 for n,g in [('C3 wet VSD',wg),('E+ York vanes',vg)]:out[n]=rr*sum(g)/(g[0]+g[1]*rr+g[2]*rr*rr)
 for d in range(1,4):
  X=np.stack([(rt-1)**j for j in range(1,d+1)],axis=1);Z=np.stack([(rr-1)**j for j in range(1,d+1)],axis=1)
  out['Direct COP fit '+str(d)]=1+Z@np.linalg.lstsq(X,ct-1,rcond=None)[0]
  out['Inverse COP fit '+str(d)]=1/(1+Z@np.linalg.lstsq(X,1/ct-1,rcond=None)[0])
 # power fraction b0+b1*r+b2*r², nonnegative and sum=1; constrained least squares via two free params.
 fit=least_squares(lambda b:(b[0]+b[1]*rt+(1-b.sum())*rt*rt-pt),[.06,.5],bounds=(0,1))
 # use explicit SLSQP simplex constraints for physical nonnegative normalized power
 from scipy.optimize import minimize
 f=minimize(lambda b:np.sum((b[0]+b[1]*rt+b[2]*rt*rt-pt)**2),[.05,.5,.45],bounds=[(0,1)]*3,constraints=[{'type':'eq','fun':lambda b:b.sum()-1}],method='SLSQP')
 b=f.x;out['C-Thermo normalized loss shape']=rr/(b[0]+b[1]*rr+b[2]*rr*rr)
 out['Local power map']=rr/np.interp(rr,rt,pt,left=np.nan,right=np.nan)
 return out
rows=[];sec=[]
for i in range(1,len(r)-1):
 tr=np.arange(len(r))!=i
 for n,v in plr_models(tr,[r[i]]).items():rows.append([n,r[i],c[i],v[0],p[i],r[i]/v[0]])
for i in range(len(r)-1):
 if i+1==len(r)-1:continue # preserve anchor r=1 as calibration point; never score it
 tr=np.ones(len(r),bool);tr[i:i+2]=False
 for n,v in plr_models(tr,r[i:i+2]).items():sec.append([n,r[i],r[i+1],(c[i+1]-c[i])/(r[i+1]-r[i]),(v[1]-v[0])/(r[i+1]-r[i])])
a=pd.DataFrame(rows,columns=['model','PLR','COP_rel','prediction','power_rel','power_pred']);a.to_csv(O/'zhang_plr_predictions.csv',index=False);b=pd.DataFrame(sec,columns=['model','low','high','actual_secant','pred_secant']);b.to_csv(O/'zhang_plr_secants.csv',index=False)
ms=[]
for n,h in a.groupby('model'):
 v=b[b.model==n].dropna();m=score(h.COP_rel,h.prediction);z=score(h.power_rel,h.power_pred);nr=100*np.sqrt(np.mean((v.actual_secant-v.pred_secant)**2))/np.sqrt(np.mean(v.actual_secant**2)) if len(v) else np.nan
 ms.append([n,m[0],m[1],z[1],len(v),nr,100*np.mean(np.sign(v.actual_secant)==np.sign(v.pred_secant)) if len(v) else np.nan])
pd.DataFrame(ms,columns=['model','n','COP_WAPE_pct','power_WAPE_pct','n_secants','secant_NRMSE_pct','sign_pct']).to_csv(O/'zhang_plr_metrics.csv',index=False)
grid=np.linspace(r.min(),1,151);plot('York published PLR curve | relative COP','PLR','COP / full-load COP',grid,plr_models(np.ones(len(r),bool),grid),r,c,'Zhang_York_PLR_relative.png','Published PLR ratings')
# C-Thermo / Gordon-Ng conditional full-load measured-Q. These cannot predict Q alone. GN simplified variant as committed.
pts=pd.read_csv(O/'all_catalog_points.csv');records=[];der=[]
for name,ds in pts[pts.capacity_kW.notna()].groupby('dataset'):
 ds=ds.reset_index(drop=True);is_dry=name in ['TICA','Trane','Daikin'];s=ds.CHWS_C.values;t=ds.sink_C.values;q=ds.capacity_kW.values;p=ds.input_kW.values
 def fitted(m,idx):
  U=s+273.15-2;V=np.maximum(t+(12 if is_dry else 7),25)+273.15;L=V/U-1
  # full load: P0+P2 not separately identifiable. q*l*alpha + fixed loss; alpha>=1 for assumed lift.
  X=np.stack([q*L,np.ones(len(q))],1); b=lsq_linear(X[m],p[m],bounds=([1,0],[np.inf,np.inf])).x;out={'C-Thermo full-load reduced':X[idx]@b}
  # GN water inlet/outlet temperatures; not adapted to dry air with unknown condensing state.
  if not is_dry:
   U=s+273.15;V=t+273.15;Rmax=.95*min(U/q); # constrain over ALL observed input conditions, no target power use
   def fun(b):
    R,S,Lk=b;return (R*q*q/U+S*V+(q+Lk)*(V/U-1))/(1-R*q/U)
   fit=least_squares(lambda b:(fun(b)-p)[m],[.01,.02,1],bounds=([0,0,0],[Rmax,5,10000]),max_nfev=1000)
   out['Gordon-Ng simplified conditional']=fun(fit.x)[idx]
  return out
 for axis,arr in [('CHWS_C',s),('sink_C',t)]:
  for level in np.unique(arr)[1:-1]:
   ix=np.flatnonzero(arr==level);m=arr!=level
   for n,v in fitted(m,ix).items():
    for j,w in zip(ix,v):records.append([name,n,axis,level,q[j]/p[j],q[j]/w,p[j],w])
  other='sink_C' if axis=='CHWS_C' else 'CHWS_C'
  for fix,g in ds.groupby(other):
   ix=g.sort_values(axis).index.values
   for a,b in zip(ix[:-1],ix[1:]):
    tr=np.ones(len(q),bool);tr[[a,b]]=False;dx=arr[b]-arr[a]
    for n,v in fitted(tr,np.array([a,b])).items():der.append([name,n,axis,fix,(q[b]/p[b]-q[a]/p[a])/dx,(q[b]/v[1]-q[a]/v[0])/dx])
f=pd.DataFrame(records,columns=['dataset','model','axis','level','COP','pred_COP','power','pred_power']);f.to_csv(O/'conditional_thermo_predictions.csv',index=False);d=pd.DataFrame(der,columns=['dataset','model','axis','fixed','actual_secant','pred_secant']);d.to_csv(O/'conditional_thermo_secants.csv',index=False)
rows=[]
for (name,n),h in f.groupby(['dataset','model']):rows.append([name,n,*score(h.COP,h.pred_COP)[:2],score(h.power,h.pred_power)[1]])
pd.DataFrame(rows,columns=['dataset','model','n','COP_WAPE_pct','power_WAPE_pct']).to_csv(O/'conditional_thermo_metrics.csv',index=False)
# SOLhycool: observed dry rejection, variable measured controls; not EIR observations.
a=pd.read_csv(R/'inputs/solhycool.csv');a=a[a.row!=15].copy();a['Cw']=4180*a.flow/3600;a['D']=a.Tin-a.DB;a['Q']=a.Cw*(a.Tin-a.Tout);a['fan_frac']=a.fan/100;a['Qcond']=4180*a.qc/3600*(a.Tc_out-a.Tc_in);a['system_EIR']=a.power/a.Qcond
active=a[(a.flow>0)&(a.fan>0)&(a.D>0)&(a.Q>=0)&(a.Q<=a.Cw*a.D)].copy();a.to_csv(O/'solhycool_observed_boundaries.csv',index=False)
def dryfit(tr,te):
 D=tr.D.values;C=tr.Cw.values;fan=tr.fan_frac.values;y=tr.Q.values;d=te.D.values;c=te.Cw.values;f=te.fan_frac.values;bound=c*d
 out={};out['Constant capacity screened']=np.minimum(y.mean(),bound)
 for deg in [1,2,3]:
  X=np.stack([D**k for k in range(1,deg+1)],1);Z=np.stack([d**k for k in range(1,deg+1)],1);coef=np.linalg.lstsq(X,y,rcond=None)[0];out['Capacity poly '+str(deg)]=np.clip(Z@coef,0,bound)
 fit=least_squares(lambda b:C*np.maximum(D-b[0],0)-y,[5],bounds=(0,100));out['E5 fixed approach']=c*np.maximum(d-fit.x[0],0)
 k=np.dot(C*D,y)/np.dot(C*D,C*D);out['Constant effectiveness']=np.clip(k,0,1)*bound
 # legacy variable-flow model grid, exactly from cooling_gate3.
 best=min(((np.sum((C*D*(-np.expm1(-UA*fan**n/C))-y)**2),UA,n) for UA in np.arange(.25,30.001,.25) for n in [.25,.5,.75,1,1.5,2]),key=lambda x:x[0]);_,UA,n=best;out['Variable-flow conductance (prior)']=bound*(-np.expm1(-UA*f**n/c))
 # 2-stream crossflow NTU, approximate air flow proportional to fan. UA const * fan exponent. Unknown air-side params fit jointly, not measured.
 def hx(c,d,f,b):
  ua,ca,n=b;ac=np.maximum(ca*f,1e-8);mi=np.minimum(c,ac);ma=np.maximum(c,ac);nt=ua*f**n/mi;cr=mi/ma;eps=-np.expm1(nt**.22/cr*np.expm1(-cr*nt**.78));return eps*mi*d
 fit=least_squares(lambda b:hx(C,D,fan,b)-y,[15,25,.8],bounds=([.01,.1,0],[300,500,3]),max_nfev=1000);out['Crossflow NTU fitted airflow proxy']=hx(c,d,f,fit.x)
 return out
rr=[]
for date,g in active.groupby('date'):
 tr=active[active.date!=date]
 for n,v in dryfit(tr,g).items():
  for (_,row),p in zip(g.iterrows(),v):rr.append([n,row.row,date,row.Q,p])
res=pd.DataFrame(rr,columns=['model','row','date','actual_Q','pred_Q']);res.to_csv(O/'solhycool_capacity_predictions.csv',index=False);rows=[]
for n,g in res.groupby('model'):rows.append([n,*score(g.actual_Q,g.pred_Q)])
pd.DataFrame(rows,columns=['model','n','WAPE_pct','RMSE_kW','bias_kW']).to_csv(O/'solhycool_capacity_metrics.csv',index=False)
# fixed-control example at two actually close states: 100% fan and approx 14 m3/h, same date; no branch power.
match=active[(active.fan==100)&(abs(active.flow-14)<.1)];ds=np.linspace(2,30,151);test=pd.DataFrame({'D':ds,'Cw':4180*14/3600,'fan_frac':1.});v=dryfit(active,test)
plot('SOLhycool | conditional dry capacity at 100% fan, 14 m³/h','Tin − DB (K)','Dry heat rejection (kW)',ds,v,match.D,match.Q,'SOLhycool_fixed_condition_capacity.png','Approx. matched observations, same date')
# EIR per assumed 1 kW of incremental power; not actual EIR. Local E1/E2 anchored to just two observed Q points.
unit={n:np.where(q>0,1/q,np.nan) for n,q in v.items()};xd=match.D.values;ye=1/match.Q.values
if len(match)>=2:
 unit['E1 local ratio (2 points)']=np.where((ds>=xd.min())&(ds<=xd.max()),ye.mean(),np.nan);beta=np.polyfit(xd,ye,1);unit['E2 local ratio (2 points)']=np.where((ds>=xd.min())&(ds<=xd.max()),np.polyval(beta,ds),np.nan)
plot('SOLhycool | assumed 1 kW active power (NOT measured EIR)','Tin − DB (K)','Scenario EIR (kW/kW)',ds,unit,[],[],'SOLhycool_EIR_assumption_only.png','No measured branch EIR')
# Measured whole-condenser system EIR vs DB, uncontrolled conditions; not branch EIR.
fig,ax=plt.subplots(figsize=(7,4));ax.scatter(a.DB,a.system_EIR,facecolors='white',edgecolors='black');ax.set(xlabel='Outdoor DB (°C)',ylabel='Combined system P / condenser duty (kW/kW)',title='SOLhycool | measured system EIR, varying modes and controls');ax.grid(alpha=.18);fig.tight_layout();fig.savefig(P/'SOLhycool_system_EIR_scatter.png');plt.close(fig)
print('SOL active',len(active),'matched',len(match),'dates',active.date.nunique());print(pd.read_csv(O/'solhycool_capacity_metrics.csv').to_string(index=False));print(pd.read_csv(O/'zhang_plr_metrics.csv').to_string(index=False));print(pd.read_csv(O/'conditional_thermo_metrics.csv').to_string(index=False))
