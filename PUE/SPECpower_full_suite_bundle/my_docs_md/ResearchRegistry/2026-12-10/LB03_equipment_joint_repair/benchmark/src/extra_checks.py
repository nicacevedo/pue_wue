"""Targeted controlled tests: exact shared heat, source-implementation sensitivities,
legacy IT models, and measured SOLhycool topology. Run after run_benchmark.py.
These are new comparison experiments, not author paper results.
"""
from pathlib import Path
import numpy as np,pandas as pd
import project_model as pm,watersplit as ws
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'results'
w=pd.read_csv(ROOT/'inputs/shared_weather.csv')
# 1. WaterSplit identical rejected duty: no equipment or choice confounding.
# Use both temperatures on same hourly records, and common 1 MW duty, 3 K approach, 5 K range.
q=1000.;db=w.db.to_numpy();wb=w.wb.to_numpy();tw=wb+3;ti=tw+5;D=np.maximum(db-wb,0.)
cap=1200.;e0,f,twb_actual,mw,rng=pm.braun(np.full(len(w),q),cap,db,wb,tw)
hfg=2500.9-2.36*(tw+2.5)
forms={'WaterSplit-m1':ws.wue(wb,1)*q,'WaterSplit-m2':ws.wue(wb,2)*q,'W-Latent':3600*q/hfg,'W-QZ10':36*q/(4.18*(7-D**1.1/(ti-wb))),'W-Braun achieved state':e0,**{f'W{i}':pm.evap(q,cap,i,db,wb,e0,f) for i in (1,2,3,4)}}
rows=[]
for label,val in forms.items():
 for i,v in enumerate(np.broadcast_to(val,(len(w),))):rows.append(dict(case=w.case.iloc[i],hour=w.hour.iloc[i],model=label,db=db[i],wb=wb[i],q_rej_kw=q,assumed_inlet_C=ti[i],braun_achieved_C=twb_actual[i],braun_f=f[i],reported_L_per_h=v,intensity_L_per_kWh_rejected=v/q,latent_equiv_fraction=v*hfg[i]/(3600*q),qz_denominator=7-D[i]**1.1/(ti[i]-wb[i])))
pd.DataFrame(rows).to_csv(OUT/'matched_rejected_heat.csv',index=False)
# 2. Code-assumption perturbations: change one term at a time. No claims of correction/validation.
rows=[]
for case,g in w.groupby('case',sort=False):
 for share in [0,.5,1.]:
  for var in ['original','DB+10','fan mass balance','shared fan only']:
   a=ws.hybrid(g.wb.to_numpy(),share,1000,1,db=g.db.to_numpy(),variant=var)
   rows.append(dict(case=case,wet_share=share,variant=var,PUE=a['P'].mean()/1000,WUE=a['E'].mean()/1000,tower_fan_kw=a['Pfan'].mean(),hall_fan_kw=a['Phall'].mean(),dry_compressor_kw=a['Pch_d'].mean()))
pd.DataFrame(rows).to_csv(OUT/'watersplit_implementation_sensitivity.csv',index=False)
rows=[]
for t in np.arange(25,46,2.5):
 a=ws.hybrid(24,0.,1000);b=pm.plant(t,24,1000,0.,3,mech_only=True,boundary='watersplit',app=3.)
 for model,res in [('WaterSplit original',a),('WaterSplit DB+10 variant',ws.hybrid(24,0.,1000,db=t,variant='DB+10')),('C3-W0 matched electrical boundary',b)]: rows.append(dict(db=t,wb=24,model=model,PUE=float(res['P'])/1000,evap_L_per_kWh=float(res['E'])/1000,feasible=bool(res['ok'])))
pd.DataFrame(rows).to_csv(OUT/'fixed_wb_dry_bulb_sensitivity.csv',index=False)
# 3. Exact legacy IT coefficients and common workload inputs. No normalization or scheduling changes.
# From baseline cooling_sim.py 8e09b86d853156bd6860798d9aaa3edec2921a1b.
CPU={'Intel':(900,.655,[.2299,.7104],[.2762,.3963,.2765],[.2497,1.0553,.2623,.4607]),'AMD':(900,.420,[.2687,.7095],[.2525,.8053,-.1177],[.1934,1.8615,.5036,.1114]),'Ampere':(150,.209,[.4554,.5209],[.4631,.5042,.0829],[.4460,.7982,.3884,.2451])}
GPU_INF={'L4':(1024,.0703,.0166,[.9331,.0674],[.9278,.1285,-.0487],[.9212,.1631,.1065,-.0488]),'L40':(512,.3157,.0369,[.6493,.3840],[.6153,.5885,-.1769],[.6272,.4366,.5118,-.2120]),'4070':(256,.1933,.0157,[.5377,.4768],[.5243,.4972,-.0113],[.5437,.2818,.5348,-.0477]),'GPU06':(256,.2034,.0201,[.6040,.4147],[.5812,.7223,-.2556],[.5953,.2517,.6786,-.3096])}
GPU_TR={'A100':(1024,.3138,.0484,[.6139,.4216],[.5891,.5632,-.1904],[.6023,.3062,.6286,-.2247]),'MI210':(512,.1510,.0420,[.4422,.5255],[.4662,.2254,.2411],[.4552,.5690,.2192,.2964])}
def f(x,m,c):
 a=c[m-1];u=np.maximum(x-.1,0);return a[0]+a[1]*x if m==1 else a[0]+a[1]*x+a[2]*x*x if m==2 else a[0]+a[1]*np.minimum(x,.1)+a[2]*u+a[3]*u*u
h=np.arange(24);bump=lambda c,d:np.exp(-.5*(np.minimum(abs(h-c),24-abs(h-c))/d)**2);unit=lambda a:a/a.sum()
xweb=.30+.08*bump(13,4)+.10*bump(10,1.5)+.10*bump(20,2);arrivals=3.6*(.5*unit(bump(18,1.5))+.5*unit(bump(1,1.5)));xbatch=np.zeros(24);backlog=0.
for i in range(24):
 backlog+=arrivals[i];xbatch[i]=min(backlog,.8-xweb[i]);backlog-=xbatch[i]
assert backlog<1e-8 and np.all(np.cumsum(xbatch)[12:]>=np.cumsum(arrivals)[:-12]-1e-8)
x=xweb+xbatch;inf=.30+.40*bump(21,2.5);g=~np.isin(h,[17,18,19,20]);assert x.max()<=.8+1e-10 and g.sum()==20
power=[];IT={}
for m in (1,2,3):
 pcpu=sum(n*p*f(x,m,c) for n,p,*c in CPU.values());pinf=1.5*sum(n*p*f(inf,m,c) for n,p,_,*c in GPU_INF.values());ptr=1.5*sum(n*np.where(g,p*f(1.,m,c),idle) for n,p,idle,*c in GPU_TR.values());P=(pcpu+pinf+ptr)*1.07;IT[m]=P
 for i in range(24):power.append(dict(hour=i,model=f'P{m}',web=xweb[i],batch=xbatch[i],cpu_load=x[i],inference_load=inf[i],training_active=int(g[i]),CPU_kW=pcpu[i],inference_kW=pinf[i],training_kW=ptr[i],IT_kW=P[i]))
pd.DataFrame(power).to_csv(OUT/'common_workload_P_models.csv',index=False)
# Fixed same physical plant across P1-P3, same weather and s. WS has no hardware-level model.
# Plant size held across P fits; compare at a common conservative size, not a changed plant for each fit.
rows=[];pk=max(np.max(a) for a in IT.values())
for case,gg in w.groupby('case',sort=False):
 db=gg.db.to_numpy();wb=gg.wb.to_numpy()
 for m,P in IT.items():
  for share in [0,.5,1.]:
   for model,a in [('WaterSplit-m1',ws.hybrid(wb,share,P,1)),('WaterSplit-m2',ws.hybrid(wb,share,P,2)),('C3-W0',pm.plant(db,wb,P,share,3,0,peak=pk,app=3,mech_only=True,boundary='watersplit')),('C3-W3',pm.plant(db,wb,P,share,3,3,peak=pk,app=3,mech_only=True,boundary='watersplit'))]:
    rows.append(dict(case=case,IT_model=f'P{m}',cooling_water_model=model,wet_share=share,IT_MWh=P.sum()/1000,facility_MWh=a['P'].sum()/1000,evap_or_loss_m3=a['E'].sum()/1000,PUE=a['P'].sum()/P.sum(),WUE=a['E'].sum()/P.sum(),feasible_hours=int(a['ok'].sum()),capacity_peak_kW=pk))
pd.DataFrame(rows).to_csv(OUT/'common_workload_full_chain.csv',index=False)
# 4. Measured SOLhycool topology: diagnostic mixing, using the reported measured streams.
D=next((ROOT/'work').rglob('cc_out_exp.csv'));e=pd.read_csv(D);qdc=e.qdc;qw=e.qwct;qc=e.qc
qwp=qc*e.Rp;qws=qdc*e.Rs; bypass=qdc-qws
T_orig=(qdc*e.Tdc_out+qw*e.Twct_out)/(qdc+qw)
T_cons=(bypass*e.Tdc_out+qw*e.Twct_out)/(bypass+qw)
q_w=q_wet=qw/3.6*4.18*(e.Twct_in-e.Twct_out);q_d=qdc/3.6*4.18*(e.Tdc_in-e.Tdc_out);q_c=qc/3.6*4.18*(e.Tc_out-e.Tc_in)
rows=pd.DataFrame(dict(index=np.arange(len(e)),qc_m3h=qc,qdc_m3h=qdc,qwct_m3h=qw,series_flow_est=qws,wet_parallel_est=qwp,mixer_legacy_C=T_orig,mixer_bypass_C=T_cons,observed_condenser_in_C=e.Tc_in,wet_heat_kW=q_w,dry_heat_kW=q_d,condenser_heat_kW=q_c))
rows.to_csv(OUT/'solhycool_topology_check.csv',index=False)
print('Topology measured: naive flow WAPE=',100*(qdc+qw-qc).abs().sum()/qc.sum(),'bypass flow WAPE=',100*(bypass+qw-qc).abs().sum()/qc.sum(),'original mix MAE=',(T_orig-e.Tc_in).abs().mean(),'bypass mix MAE=',(T_cons-e.Tc_in).abs().mean(),'heat WAPE=',100*(q_w+q_d-q_c).abs().sum()/q_c.sum())
# 5. FlexCoolDC equation 9b water correlation: no full model claim, apply common heat/flow/T state.
# Published COC=3, alpha drift 0.001? Do not invent drift; report blowdown/makeup without drift and flag.
# For Karimi Eq.1, use table 1 specified supply air flow and fan efficiencies; other equations require supplement.
rows=[]
for case,g in w.groupby('case',sort=False):
 db=g.db.to_numpy();wb=g.wb.to_numpy();Q=np.full(len(g),1000.);tw=wb+4;tin=tw+5
 e=36*Q/(4.18*(7-(db-wb)**1.1/(tin-wb)))
 for i in range(len(g)):
  rows.append(dict(case=case,hour=i,qrej_kw=1000,db=db[i],wb=wb[i],evap_qz_Lh=e[i],FlexCool_COC3_makeup_excluding_drift_Lh=e[i]*1.5,project_COC4_makeup_excluding_drift_Lh=e[i]*4/3))
pd.DataFrame(rows).to_csv(OUT/'flexcool_accounting_bridge.csv',index=False)
# Karimi known component at 4 MW: airflow ratio 0.0614 m3/s per kW, dp700 Pa, eta .77*.9*.9.
# per Eq.1 and Table1, compared to legacy hall fan at same sensible IT heat; boundary/flows differ.
rows=[]
for it in [1000,4000]:
 for name,V,dp,eta in [('Karimi Table 1 CRAH',.0614*it,700,.77*.9*.9),('project CRAH idealized',it/(1.2*1.006*12),400,.65)]:
  rows.append(dict(IT_kW=it,model=name,airflow_m3s=V,pressure_pa=dp,efficiency=eta,fan_kW=V*dp/eta/1000,fan_fraction_IT=V*dp/eta/1000/it))
pd.DataFrame(rows).to_csv(OUT/'karimi_fan_component_bridge.csv',index=False)
print('Extra checks complete')
