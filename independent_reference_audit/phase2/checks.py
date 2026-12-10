"""Independent reference comparison, not validation of user repository. numpy required."""
import numpy as np, itertools, json, csv
from pathlib import Path
D=Path(__file__).parent
# LBNL Buildings v10.1.1 ElectricEIR records (published parameter sets).
# q nominal kW, nominal COP, capacity biquad, EIR temp biquad, EIR PLR quadratic, max PLR
R={
'Carrier 897 kW VSD': [896.7,7.23,[.5559679,.07630860,-.001431181,.02167593,-.0006233447,-.0009876498],[.6511011,.04948557,-.0008152733,.02322946,.0001990802,-.002669401],[.203638,-.39132,1.187172],1.04],
'Carrier 897 kW vanes': [896.7,6.50,[.7009156,.02151274,-.000602965,.01864266,-.001084545,.001418575],[.8527749,-.004336881,.0008972177,-.001888039,.0008648075,-.001438797],[.3323416,.2561103,.4106954],1.02]}
# Shared valid temperature domain; use only above minimum unloading ratio 0.20.
def bi(a,x,y): return np.dot(a,[1,x,x*x,y,y*y,x*y])
def ref(r,q,t,x=9.82):
    n,c,a,b,d,m=r
    if not (5.56<=x<=10 and 12.78<=t<=23.89): raise ValueError('temperature domain')
    cap=n*bi(a,x,t); p=q/cap
    if not .2<=p<=m: raise ValueError('PLR domain')
    return cap/c*bi(b,x,t)*np.dot(d,[1,p,p*p])
def feat(q,t,n):
    z=q/n; w=(t-18)/6
    return [1,z,z*z,w,z*w]
def fit(r):
    n=r[0]; a=[]; b=[]
    for t in [13,18,23.89]:
        for f in [.3,.5,.7,.9]:
            q=n*f; a.append(feat(q,t,n)); b.append(ref(r,q,t))
    return np.linalg.lstsq(a,b,rcond=None)[0]
def predict(r,coef,q,t,mode):
    return ref(r,q,t) if mode=='ref' else q/r[1] if mode=='constant' else float(np.dot(feat(q,t,r[0]),coef))
def errs(a,b):
    a=np.array(a); b=np.array(b); return dict(mape_pct=float(np.mean(abs(b-a)/a)*100),max_abs_pct=float(np.max(abs(b-a)/a)*100),rmse_kW=float(np.sqrt(np.mean((b-a)**2))))
results={}; rows=[]
for name,r in R.items():
    n=r[0]; co=fit(r); a=[]; b=[]; c=[]
    for t in [14.5,16.5,19.5,21.5,23]:
        for f in [.35,.45,.6,.8,.85]:
            q=n*f; y=ref(r,q,t); p=q/r[1]; s=predict(r,co,q,t,'surrogate'); a.append(y); b.append(p); c.append(s); rows.append([name,q,t,y,p,s])
    results[name]={'constant':errs(a,b),'surrogate':errs(a,c),'coefficients':co.tolist(),'examples':[{ 'thermal_kW':n*f,'condenser_C':t,'chiller_kW':ref(r,n*f,t),'COP':n*f/ref(r,n*f,t)} for t in [13,23.89] for f in [.35,.8]]}
with (D/'chiller_holdout.csv').open('w') as f:
    w=csv.writer(f);w.writerow(['record','thermal_kW','condenser_inlet_C','reference_kW','constant_COP_kW','surrogate_kW']);w.writerows(rows)
# Synthetic six-hour scheduling, exact enumeration, no preemption, fixed installed capacity.
# Base IT is always on. 3 jobs each add fixed IT kW while running. Same feasible set all models.
# q=IT+20 kW (fixed heat into water); 15 kW tower/other auxiliaries, outside loop.
# Tower loop heat = q+chiller, illustrative net evap intensity 1.25 L/kWh_th.
# Cost only energy charge, water only direct evap + attributed indirect. No forecast errors.
r=R['Carrier 897 kW VSD']; co=fit(r); rng=np.random.default_rng(20261210)
starts=list(itertools.product(range(0,4),range(1,5),range(0,6)))
loads=[]; sched=[]
for s in starts:
    v=np.zeros(6)
    for t,d,p in zip(s,[2,2,1],[125,145,110]):v[t:t+d]+=p
    if max(v)<=310: sched.append(s);loads.append(v)
loads=np.array(loads)
ties=[]
summary={o:{m:[] for m in ['constant','surrogate']} for o in ['energy','cost','water']}
for k in range(250):
    base=rng.uniform(270,390,6); t=rng.uniform(13,23.89,6); price=rng.uniform(.07,.16,6); grid=rng.uniform(.2,3,6)
    it=base+loads;q=it+20
    scores={}
    for mode in ['ref','constant','surrogate']:
        ch=np.array([[predict(r,co,qq,tt,mode) for qq,tt in zip(qqs,t)] for qqs in q]); assert np.all(ch>0)
        facility=it+35+ch; water=1.25*(q+ch)+facility*grid
        scores[mode]={'energy':facility.sum(axis=1),'cost':(facility*price).sum(axis=1),'water':water.sum(axis=1)}
    for o in summary:
        truth=scores['ref'][o]; opt=truth.min()
        if o=='energy':
            vals=scores['constant'][o]; mask=np.isclose(vals,vals.min(),rtol=0,atol=1e-8); ties.append(int(mask.sum()))
        for m in summary[o]:
            i=int(np.argmin(scores[m][o])); diff=truth[i]-opt
            summary[o][m].append((diff>1e-7,100*diff/opt,diff))
results['scheduling']={'scenarios':250,'feasible_schedules_each':len(sched),'constant_energy_tie_counts':sorted(set(ties)),'objective_regret':{o:{m:{'nonoptimal_pct':100*np.mean([a[0] for a in z]),'mean_regret_pct':np.mean([a[1] for a in z]),'max_regret_pct':max(a[1] for a in z),'mean_absolute_regret':np.mean([a[2] for a in z]),'max_absolute_regret':max(a[2] for a in z)} for m,z in v.items()} for o,v in summary.items()}}
# Macknick 2012 published technology medians gal/MWh converted to L/kWh.
gal=3.785411784/1000
results['gas_water']={k:v*gal for k,v in {'tower_CC_consumption':205,'once_through_CC_consumption':100,'dry_CC_consumption':2,'tower_CC_withdrawal':255,'once_through_CC_withdrawal':11380}.items()}
(D/'results.json').write_text(json.dumps(results,indent=2)+'\n'); print(json.dumps(results,indent=2))
