"""Reduced Merkel thermal component with source airflow proxy. Strictly screen fan-correlation range; no power or HX validation."""
from pathlib import Path
import numpy as np,pandas as pd, matplotlib.pyplot as plt
from scipy.optimize import least_squares, brentq
R=Path(__file__).parent;O=R/'results';P=R/'plots';a=pd.read_csv(O/'almeria_derived.csv');a=a[a.w_fan>=30].copy()
def hs(t):
 p=.61094*np.exp(17.625*t/(t+243.04));w=.621945*p/(101.325-p);return 1.006*t+w*(2501+1.86*t)
tgrid=np.linspace(-30,65,5001);hgrid=hs(tgrid)
def merkel(te,b):
 C=te.Cw.values;w=te.WB.values;tin=te.Tin.values;ma=te.ma.values;f=te.f.values;d=tin-w;hin=hs(w);lo=np.zeros_like(C);hi=np.minimum(C*d,ma*(hs(tin)-hin));UA=b[0]*f**b[1]
 for _ in range(36):
  q=(lo+hi)/2; wo=np.interp(hin+q/ma,hgrid,tgrid);cp=np.divide(q/ma,wo-w,out=(hs(w+.01)-hin)/.01,where=wo-w>1e-7);Ca=ma*cp;mi=np.minimum(C,Ca);mx=np.maximum(C,Ca);cr=mi/mx;ntu=UA*cp/1.006/mi;exp=np.exp(-ntu*(1-cr));eps=np.divide(1-exp,1-cr*exp,out=ntu/(1+ntu),where=abs(1-cr)>1e-7);pred=eps*mi*d;good=pred>=q;lo=np.where(good,q,lo);hi=np.where(good,hi,q)
 return (lo+hi)/2
def proxy(te,b):return te.Cw*te.D*(-np.expm1(-b[0]*te.f**b[1]/te.Cw))
def fit(tr,func):return least_squares(lambda b:np.asarray(func(tr,b))-tr.Q.values,[10,.8],bounds=([.001,0],[500,4]),max_nfev=300).x
rows=[]
for group,te in a.groupby('campaign'):
 tr=a[a.campaign!=group]
 for n,f in [('Reduced Merkel mean-cp counterflow',merkel),('Wet conductance proxy',proxy)]:
  b=fit(tr,f);v=f(te,b)
  for i,x in zip(te.index,v):rows.append([group,i,n,te.loc[i,'Q'],x,b[0],b[1]])
r=pd.DataFrame(rows,columns=['campaign','row','model','Q','pred_Q','UA_or_K','fan_exp']);r.to_csv(O/'almeria_literature_predictions.csv',index=False);m=[]
for n,g in r.groupby('model'):
 e=g.pred_Q-g.Q;m.append([n,len(g),100*abs(e).sum()/g.Q.sum(),np.sqrt(np.mean(e*e)),e.mean()])
pd.DataFrame(m,columns=['model','n','WAPE_pct','RMSE_kW','bias_kW']).to_csv(O/'almeria_literature_metrics.csv',index=False)
# Native default correlation design feasibility check before any fit. Design point per dataset README Tin40 WB21 range7, flow6.9 kg/s. Assume full air design; if no valid root, abstain.
york=np.array([-.359741205,-.055053608,.0023850432,.173926877,-.0248473764,.00048430224,-.005589849456,.0005770079712,-1.342427256e-5,2.84765801111111,-.121765149,.0014599242,1.680428651,-.0166920786,-.0007190532,-.025485194448,4.87491696e-5,2.719234152e-5,-.06537662555556,-.002278167,.0002500254,-.0910565458,.00318176316,3.8621772e-5,-.0034285382352,8.56589904e-6,-1.516821552e-6]);cool=np.array([.52049709836241,-10.617046395344,10.7292974722538,-2.74988377158227,4.73629943913743,-8.25759700874711,1.57640938114136,6.51119643791324,1.50433525206692,-3.2888529287801,.02577861453538,.18246428931525,-.08189472914009,-.21501000399629,.01867413096353,.053682417759,-.00270968955115,.00112277498589,-.00127758497498,7.60420796601607e-5,1.43600088336017,-.5198695909109,.11733957691051,1.50492810819924,-.13589890592697,-.15257758186651,-.05338438281146,.00493294869566,-.00796260394174,.00022261982862,-.05439520015681,.00474266879162,-.01858546718156,.00115667701294,.00080737066446]);
def yapp(w,rg,fr,fa):return york@np.array([w**i*rg**j*(fr/fa)**k for k in range(3) for j in range(3) for i in range(3)])
def capp(w,r,b,a):return cool@np.array([1,a,a*a,a**3,b,a*b,a*a*b,b*b,a*b*b,b**3,w,a*w,a*a*w,b*w,a*b*w,b*b*w,w*w,a*w*w,b*w*w,w**3,r,a*r,a*a*r,b*r,a*b*r,b*b*r,w*r,a*w*r,b*w*r,w*w*r,r*r,a*r*r,b*r*r,w*r*r,r**3])
checks=[]
for n,f in [('YorkCalc',yapp),('CoolTools',capp)]:
 g=np.linspace(.75,1.25,1001);app=np.array([f(21,7,x,1) for x in g]);checks.append([n,12,app.min(),app.max(),bool(app.min()<=12<=app.max()),n=='YorkCalc' or 12<=11.1])
pd.DataFrame(checks,columns=['model','design_approach_C','min_default_approach_C','max_default_approach_C','root_in_valid_flow_ratio','design_approach_in_domain']).to_csv(O/'almeria_default_correlation_design_check.csv',index=False)
print('Merkel eligible',len(a),a.groupby('campaign').size().to_dict());print(pd.read_csv(O/'almeria_literature_metrics.csv').to_string(index=False));print(pd.read_csv(O/'almeria_default_correlation_design_check.csv').to_string(index=False))
