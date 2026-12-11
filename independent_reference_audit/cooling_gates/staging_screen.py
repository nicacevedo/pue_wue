"""Fixed-load staging subproblem, no coupling feedback. Illustrative 2h dwell, no OEM claim."""
import os,sys,json,pathlib,numpy as np
p=pathlib.Path(__file__).parent;os.chdir(p);sys.argv=[sys.argv[0]];ns={};exec((p/'canonical_prefix.py').read_text(),ns)
assert (p/'Sim_figs/braun_table_setpoint_fmin0.30_wb1.npy').exists()
def dwell(cost):
 # states (unit mask, previous mask); free initial prehistory; terminal obligation carried forward.
 # 2h minimum dwell: cannot reverse previous transition immediately. No cycling within this hourly commitment is enforced.
 masks=range(16);states={(m,m):(cost[0,m.bit_count()],[m]) for m in masks if np.isfinite(cost[0,m.bit_count()])}
 for t in range(1,len(cost)):
  nxt={}
  for (m,prev),(v,path) in states.items():
   for a in masks:
    if (a^m)&(m^prev):continue
    w=v+cost[t,a.bit_count()];key=(a,m)
    if np.isfinite(w) and (key not in nxt or w<nxt[key][0]):nxt[key]=(w,path+[a])
  states=nxt
 return min(states.values(),key=lambda x:x[0]) if states else None
res=[]
for r in json.loads((p/'native_results.json').read_text())['results']:
 if r['water_model']!=0:continue
 day=r['day'];db,wb=ns['use'](day);s=r['schedule'];x=ns['BASE']+ns['DX']*np.array(s['batch_steps']);g=np.array(s['training']);share=np.array(s['wet_share']);m=np.array(s['approach']);G=ns['flows'](x,g,share,3,0,3,db,wb,mode=m)
 for branch,typ in [('wet','tower'),('dry','air')]:
  q=G['Qc_'+branch];cap=G['cap_ch_'+branch]/4;tc=np.maximum(G['T_cw'],18) if branch=='wet' else db;curve=ns['curve_set'](typ);xa,ya=curve['ahri'];b=ns['biq'];quad=ns['quad'];eir=b(curve['eirft'],ns['x_chw'](typ),ns['t_cd'](typ,tc))/(ns['COP_REF'][typ]*b(curve['eirft'],xa,ya)*quad(curve['eirfplr'],1.));lo=curve['plr_lo'];C=np.full((24,5),np.inf);C[q<=1e-9*cap,0]=0;cont=C.copy()
  for n in range(1,5):
   r=q/(n*cap);power=n*cap*eir*quad(curve['eirfplr'],np.maximum(r,lo));allow=(r<=1+1e-9)&(q>1e-9*cap);C[allow,n]=(power*np.minimum(r/lo,1))[allow];cont[allow&(r>=lo),n]=power[allow&(r>=lo)]
  baseline=C.min(1);assert np.isfinite(baseline).all();best=C.argmin(1);D=dwell(C);strict=dwell(cont);res.append({'day':day,'branch':branch,'stage_power_difference_max_kW':float(np.max(abs(baseline-G['P_ch_'+branch]))),'cycling_enabled_hourly_compressor_kWh':float(baseline.sum()),'stage_count_changes':int(np.count_nonzero(np.diff(best))),'strict_no_cycling_infeasible_hours':int(np.count_nonzero(~np.isfinite(cont.min(1)))),'dwell_2h_enabled_feasible':D is not None,'dwell_2h_enabled_kWh':None if D is None else float(D[0]),'dwell_2h_enabled_counts':None if D is None else [v.bit_count() for v in D[1]],'strict_no_cycling_dwell_feasible':strict is not None})
(p/'staging_results.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(res))
