"""Wet tower component only. 3 campaign holdout; exact duplicate removed before group split."""
from pathlib import Path
import numpy as np,pandas as pd,matplotlib.pyplot as plt
from scipy.optimize import brentq,least_squares
from numpy.polynomial.legendre import leggauss
R=Path(__file__).parent;O=R/'results';P=R/'plots';plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':150})
a=pd.read_csv(R/'inputs/almeria.csv');a=a.drop_duplicates(subset=['Tin','Tout','Tamb','HR','q','w_fan']);pressure=101.325
# Magnus saturation pressure in kPa, approximate near relevant range; moist air enthalpy kJ/kg dry air.
def ps(t):return .61094*np.exp(17.625*t/(t+243.04))
def hum(t,rh):p=ps(t)*rh;return .621945*p/(pressure-p)
def h(t,w):return 1.006*t+w*(2501+1.86*t)
def hs(t):return h(t,hum(t,1))
def wb(t,rh):w=hum(t,rh);return brentq(lambda b:hs(b)-h(t,w)-(hum(b,1)-w)*4.186*b,-30,t+1e-6)
a['WB']=[wb(t,r/100) for t,r in zip(a.Tamb,a.HR)];a['Cw']=4180*a.q/3600;a['D']=a.Tin-a.WB;a['Q']=a.Cw*(a.Tin-a.Tout);a['f']=a.w_fan/100;a['ma']=-.0014*a.w_fan**2+.1743*a.w_fan-.7251;a['hin']=h(a.Tamb,hum(a.Tamb,a.HR/100));a['bound']=a.Cw*a.D
# Basic physical screen; temperature limit neglects pump heat etc.
a=a[(a.D>0)&(a.Q>0)&(a.Q<=a.bound)&(a.ma>0)].copy();a.to_csv(O/'almeria_derived.csv',index=False)
def predict(tr,te):
 c=tr.Cw.values;d=tr.D.values;f=tr.f.values;y=tr.Q.values;ct=te.Cw.values;dt=te.D.values;ft=te.f.values
 out={};out['Constant capacity screened']=np.minimum(y.mean(),ct*dt)
 for k in [1,2,3]:
  x=np.stack([d**i for i in range(1,k+1)],1);z=np.stack([dt**i for i in range(1,k+1)],1);b=np.linalg.lstsq(x,y,rcond=None)[0];out[f'Capacity poly {k}']=np.clip(z@b,0,ct*dt)
 b=least_squares(lambda b:c*np.maximum(d-b[0],0)-y,[5],bounds=(0,100)).x;out['Fixed wet approach']=ct*np.maximum(dt-b[0],0)
 e=np.dot(c*d,y)/np.dot(c*d,c*d);out['Constant wet effectiveness']=np.clip(e,0,1)*ct*dt
 def proxy(c,d,f,b):return c*d*(-np.expm1(-b[0]*f**b[1]/c))
 b=least_squares(lambda b:proxy(c,d,f,b)-y,[10,1],bounds=([.001,0],[500,4]),max_nfev=1000).x;out['Variable-control wet conductance proxy']=proxy(ct,dt,ft,b)
 return out
rec=[]
for g,te in a.groupby('campaign'):
 tr=a[a.campaign!=g]
 for n,v in predict(tr,te).items():
  for i,p in zip(te.index,v):rec.append([g,i,n,te.loc[i,'Q'],p])
r=pd.DataFrame(rec,columns=['heldout_campaign','row','model','Q','pred_Q']);r.to_csv(O/'almeria_capacity_predictions.csv',index=False)
rows=[]
for (camp,n),g in r.groupby(['heldout_campaign','model']):
 e=g.pred_Q-g.Q;rows.append([camp,n,len(g),100*abs(e).sum()/g.Q.sum(),np.sqrt(np.mean(e**2)),e.mean()])
for n,g in r.groupby('model'):
 e=g.pred_Q-g.Q;rows.append(['pooled',n,len(g),100*abs(e).sum()/g.Q.sum(),np.sqrt(np.mean(e**2)),e.mean()])
pd.DataFrame(rows,columns=['heldout_campaign','model','n','WAPE_pct','RMSE_kW','bias_kW']).to_csv(O/'almeria_capacity_metrics.csv',index=False)
# Near matched points (not true fixed-control derivatives); select fan~21%, flow~12, inlet~38. Input slices separately.
near=a[(abs(a.w_fan-21)<=.5)&(abs(a.q-12)<=.5)&(abs(a.Tin-38)<=1.5)].sort_values('WB');near.to_csv(O/'almeria_near_matched.csv',index=False)
for axis in ['WB','Tin']:
 g=np.linspace(near.WB.min(),near.WB.max(),151) if axis=='WB' else np.linspace(36.5,39.5,151)
 fixwb=float(near.WB.median());t=38 if axis=='WB' else g;w=g if axis=='WB' else fixwb;te=pd.DataFrame({'D':np.broadcast_to(t-w,g.shape),'Cw':4180*12/3600,'f':.21});v=predict(a,te)
 fig,ax=plt.subplots(figsize=(8,5));
 for n,p in v.items():ax.plot(g,p,label=n,lw=1.4)
 obs=near if axis=='WB' else near[abs(near.WB-fixwb)<=1.5]
 ax.scatter(obs[axis],obs.Q,facecolors='white',edgecolors='black',s=32,zorder=12,label='Near-matched observations (not exact slice)');ax.set(xlabel='Wet bulb (°C)' if axis=='WB' else 'Inlet water (°C)',ylabel='Tower heat rejection (kW)',title=f'Almería | component duty at fan 21%, flow 12 m³/h');ax.text(.5,1.015,'Tin fixed 38°C' if axis=='WB' else f'WB fixed {fixwb:.1f}°C',ha='center',transform=ax.transAxes,fontsize=9);ax.grid(alpha=.18);ax.legend(fontsize=7,ncol=2,loc='upper center',bbox_to_anchor=(.5,-.17),frameon=False);fig.tight_layout();fig.savefig(P/f'Almeria_{axis}_capacity.png');plt.close(fig)
print('Wet tower unique admissible',len(a),'by campaign',a.groupby('campaign').size().to_dict(),'near matched',len(near));print(pd.read_csv(O/'almeria_capacity_metrics.csv').query('heldout_campaign=="pooled"').to_string(index=False))
