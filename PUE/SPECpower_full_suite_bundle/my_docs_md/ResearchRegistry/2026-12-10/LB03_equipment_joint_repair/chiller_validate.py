"""Grouped RP1043 regression diagnostic; no warm-CHWS certification. Run with raw/ files and readxls binary."""
from pathlib import Path
import subprocess,io,numpy as np,pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import LeaveOneGroupOut
R=Path(__file__).parent
files=[R/'raw/Benchmark Tests'/f for f in ['normal.xls','normal1.xls','normal2.xls']]+[R/'raw/Reduced condenser water flow'/f'fwc{i}.xls' for i in [10,20,30,40]]+[R/'raw/Reduced evaporator water flow'/f'fwe{i}.xls' for i in [10,20,30,40]]
rows=[]; stats=[]
for f in files:
 d=pd.read_csv(io.StringIO(subprocess.check_output([str(R/'readxls'),str(f)],text=True)),sep='\t',low_memory=False); cols=['Time','TWE_set','TEO','TCI','TCO','TEI','Evap Tons','kW','FWC','FWE','Unit Status','Heat Balance%'];d=d[cols].apply(pd.to_numeric,errors='coerce');n=len(d)
 # Operated chiller, plausible and heat balance within 5%, stable 5-minute rolling conditions.
 mask=(d.kW>10)&(d['Evap Tons']>15)&(d.FWC>50)&(d.FWE>50)&(d['Heat Balance%'].abs()<=5)&((d.TEO-d.TWE_set).abs()<1)&(d.TCI.rolling(30,min_periods=30).std()<.35)&(d['Evap Tons'].rolling(30,min_periods=30).std()<3)&(d.kW.rolling(30,min_periods=30).std()<2)
 d=d[mask].copy();d['run']=f.stem;d['kind']='normal' if f.stem.startswith('normal') else ('condenser reduction' if f.stem.startswith('fwc') else 'evaporator reduction');stats.append(dict(run=f.stem,raw=n,retained=len(d)));rows.append(d)
a=pd.concat(rows,ignore_index=True);a['Te']=(a.TEO-32)*5/9;a['Tc']=(a.TCI-32)*5/9;a['Q']=a['Evap Tons']*3.51685284;a['EIR']=a.kW/a.Q
# fixed reference scaling, not per-holdout normalization. regress EIR via temperature/load and then flow.
q=a.Q.values/350;te=(a.Te.values-7)/5;tc=(a.Tc.values-25)/10;fw=a.FWC.values/300;fe=a.FWE.values/250
X=np.column_stack([q,q*q,te,te*te,tc,tc*tc,te*tc,q*tc]);XF=np.column_stack([X,fw,fe,fw*tc,fe*q]);a['p_const']=np.nan;a['p_TQ']=np.nan;a['p_TQflow']=np.nan
for train,test in LeaveOneGroupOut().split(X,groups=a.run):
 a.loc[test,'p_const']=a.Q.iloc[test]*a.kW.iloc[train].sum()/a.Q.iloc[train].sum()
 for xx,k in [(X,'p_TQ'),(XF,'p_TQflow')]:a.loc[test,k]=LinearRegression().fit(xx[train],a.EIR.iloc[train]).predict(xx[test])*a.Q.iloc[test]
# healthy-only train -> fault runs: stress, not normal control validation.
norm=a.kind=='normal';a['healthy_TQ']=LinearRegression().fit(X[norm],a.EIR[norm]).predict(X)*a.Q;a['healthy_TQflow']=LinearRegression().fit(XF[norm],a.EIR[norm]).predict(XF)*a.Q
m=[]
for g,d in [('all',a),*a.groupby('kind')]:
 for k in ['p_const','p_TQ','p_TQflow','healthy_TQ','healthy_TQflow']:
  e=d[k]-d.kW;m.append(dict(group=g,model=k,n=len(d),WAPE=100*e.abs().sum()/d.kW.sum(),MAE=e.abs().mean(),bias=e.mean(),negative=int((d[k]<0).sum())))
a.to_csv(R/'rp1043_points.csv',index=False);pd.DataFrame(m).to_csv(R/'rp1043_metrics.csv',index=False);pd.DataFrame(stats).to_csv(R/'rp1043_screen.csv',index=False)
print(pd.DataFrame(stats).to_string(index=False));print(a.groupby('kind')[['Te','Tc','Q','FWC','FWE']].agg(['min','max']).to_string());print(pd.DataFrame(m).to_string(index=False))
