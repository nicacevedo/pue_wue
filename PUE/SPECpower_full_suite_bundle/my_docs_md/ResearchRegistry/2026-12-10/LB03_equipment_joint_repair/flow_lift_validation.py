"""Independent temperature/flow diagnostic on screened RP1043 points.
A reduced effective-lift model, NOT the published Gordon equation or an equipment map.
Use only training-run power in fitting; at prediction solve implicit condenser heat balance.
"""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.optimize import least_squares
from sklearn.model_selection import LeaveOneGroupOut
R=Path(__file__).parent;d=pd.read_csv(R/'rp1043_points.csv');Q=d.Q.to_numpy();P=d.kW.to_numpy();Te=d.Te.to_numpy();Tc=d.Tc.to_numpy();Cw=d.FWC.to_numpy()*0.0630901964*4.18;Ce=d.FWE.to_numpy()*0.0630901964*4.18
# p = p0 + a*q + b*q*[(tc-te)+k*(q+p)/Cw]/(te+273.15)
# k=0 (entering water only) or 1 (full condenser rise). a absorbs effective approach/losses.
# Nonnegative coefficients and b>=1 enforce a nonnegative additional lift/power contribution.
def predict(x,idx,k):
 p0,a,b=x; q=Q[idx];K=Te[idx]+273.15;den=1-k*b*q/(K*Cw[idx]);return (p0+a*q+b*q*(Tc[idx]-Te[idx]+k*q/Cw[idx])/K)/den
# upper bounds keep denominator positive on all inspected points (pre-specified broad limits).
def fit(idx,k):
 return least_squares(lambda x:(predict(x,idx,k)-P[idx]),[10,.05,3],bounds=([0,0,1],[100,1,10])).x
for k,n in [(0,'lift_entering'),(1,'lift_condenser_rise')]:
 d[n]=np.nan
 for tr,te in LeaveOneGroupOut().split(Q,groups=d.run):d.loc[te,n]=predict(fit(tr,k),te,k)
 h=np.where(d.kind=='normal')[0];d['healthy_'+n]=predict(fit(h,k),np.arange(len(d)),k)
rows=[]
for group,v in [('all',d),*d.groupby('kind')]:
 for col in ['lift_entering','lift_condenser_rise','healthy_lift_entering','healthy_lift_condenser_rise']:
  err=v[col]-v.kW;rows.append(dict(group=group,model=col,n=len(v),WAPE=100*err.abs().sum()/v.kW.sum(),MAE=err.abs().mean(),bias=err.mean(),negative=int((v[col]<0).sum())))
pd.DataFrame(rows).to_csv(R/'flow_lift_metrics.csv',index=False);d[['run','Time','lift_entering','lift_condenser_rise','healthy_lift_entering','healthy_lift_condenser_rise']].to_csv(R/'flow_lift_predictions.csv',index=False);print(pd.DataFrame(rows).to_string(index=False))
