"""Canonical Python chain + accelerated Braun table regeneration.
Canonical prefix stripped only comments/blank lines; transfer FNV verified.
Accelerator cross-checked against scalar formulas, 160 cells.
Run from this directory; no canonical files modified.
"""
import os, sys, json, time, pathlib, numpy as np, numba as nb
from native_tower import calibrate,braun_hour
ROOT=pathlib.Path(__file__).parent
os.chdir(ROOT);sys.path.insert(0,str(ROOT))
@nb.njit
def sat(t):
 p=.61078*np.exp(17.27*t/(t+237.3));w=.62198*p/max(101.325-p,1e-4);return 1.006*t+w*(2501+1.86*t),w
@nb.njit
def psy(db,wb):
 ws=sat(wb)[1];w=max(1e-5,min(.05,((2501-2.326*wb)*ws-1.006*(db-wb))/max(2501+1.86*db-4.186*wb,1e-4)));return w,1.006*db+w*(2501+1.86*db)
@nb.njit
def capfun(out,rng,mw,ma,c,hi):
 ti=out+rng;hs=sat(ti)[0];cs=(hs-sat(out)[0])/rng;ms=ma*cs/(mw*4.184);ntu=c*(mw/ma)**(1-.6);x=np.exp(-ntu*(1-ms));eps=(1-x)/(1-ms*x) if abs(1-ms)>1e-6 else ntu/(1+ntu);return eps*ma*(hs-hi),ntu
@nb.njit
def solve(q,mw,ma,c,wb,hi):
 lo=wb-10.;up=70.;rng=q/(mw*4.184)
 for i in range(50):
  x=(lo+up)*.5
  if capfun(x,rng,mw,ma,c,hi)[0]<q:lo=x
  else:up=x
 return (lo+up)*.5
@nb.njit
def inv(h):
 lo=-30.;hi=100.
 for i in range(45):
  mid=(lo+hi)*.5
  if sat(mid)[0]<h:lo=mid
  else:hi=mid
 return (lo+hi)*.5
@nb.njit
def calc(q,db,wb,mw,gd,c,target,frac):
 mw=mw*frac;wi,hi=psy(db,wb);ma=gd
 if solve(q,mw,gd,c,wb,hi)<target:
  lo=.15*gd;up=gd
  if solve(q,mw,lo,c,wb,hi)<=target:ma=lo
  else:
   for i in range(40):
    m=(lo+up)*.5
    if target-solve(q,mw,m,c,wb,hi)<0:lo=m
    else:up=m
   ma=(lo+up)*.5
 out=solve(q,mw,ma,c,wb,hi);ntu=capfun(out,q/(mw*4.184),mw,ma,c,hi)[1];ho=hi+q/ma;hse=hi+(ho-hi)/(1-np.exp(-ntu));wse=sat(inv(hse))[1];wo=min(wse+(wi-wse)*np.exp(-ntu),sat(inv(ho))[1]);return ma*max(wo-wi,0.)*3600/q,ma/gd,out
@nb.njit
def table(l,db,wb,mw,gd,c,floor,app):
 a=np.empty((3,len(l),len(db),len(wb)))
 for i in range(len(l)):
  for j in range(len(db)):
   for k in range(len(wb)):
    w=min(wb[k],db[j]-.1);x,y,z=calc(1600*l[i],db[j],w,mw,gd,c,max(w+app,floor),max(.3,l[i]));a[0,i,j,k]=x;a[1,i,j,k]=y;a[2,i,j,k]=z
 return a
p=ROOT/'canonical_prefix.py';raw=p.read_bytes();h=2166136261
for a in raw:h=((h^a)*16777619)&0xffffffff
assert len(raw)==19914 and h==585215259
ns={'__name__':'audit_native','__file__':str(p)};sys.argv=[sys.argv[0]];exec(compile(raw,str(p),'exec'),ns)
cal=calibrate(1.25);print('calibrated',cal,flush=True)
rng=np.random.default_rng(20261210);maps=[];maxerr=np.zeros(3)
for floor in [18.,10.5]:
 start=time.perf_counter();a=table(ns['BR_L'],ns['BR_DB'],ns['BR_WB'],*cal,floor,4.);name='Sim_figs/braun_table_setpoint_fmin0.30'+('' if floor==18 else '_floor10.5')+'_wb1.npy';np.save(name,a)
 for z in range(80):
  i,j,k=[int(rng.integers(0,len(ns[x]))) for x in ['BR_L','BR_DB','BR_WB']];l,db,wb=ns['BR_L'][i],ns['BR_DB'][j],min(ns['BR_WB'][k],ns['BR_DB'][j]-.1);e,f,t=braun_hour(l*1600,db,wb,1.25,'setpoint',cal,setpoint=max(wb+4,floor),flow_frac=max(.3,l),full=True);maxerr=np.maximum(maxerr,abs(a[:,i,j,k]-[e/(l*1600),f,t]))
 maps.append({'floor':floor,'cells':int(a[0].size),'seconds':time.perf_counter()-start,'finite':bool(np.isfinite(a).all())});print('table',maps[-1],'maxerr',maxerr,flush=True)
assert np.max(maxerr)<1e-7
ref={'hot-dry':[6842.162968451188,6661.1559246335955,6805.138076050762,6799.206705499922,6782.094639381538], 'hot-humid':[6744.658214664027,6683.973176097111,6762.826619079458,6746.586328039191,6723.712263532561], 'mild':[6122.425606398727,6097.433453209768,6096.033303378589,6098.529414582706,6094.240054087005], 'shoulder':[6415.449949651193,6377.7792002805545,6403.97706353993,6395.345026866289,6385.152648313157], 'cold':[5508.291430865934,5539.823935010997,5489.96613189673,5513.7707191105255,5516.871756255114]}
res={'source_prefix_fnv32':h,'scalar_cells_checked':160,'table_error_max_L_per_kWh_fan_K':maxerr.tolist(),'tables':maps,'results':[],'faults':[]}
for day in ns['DAYS']:
 tdb,twb=ns['use'](day)
 for w in range(5):
  start=time.perf_counter();G=ns['flows'](ns['xg'],ns['gg'],ns['sg'],3,w,3,tdb,twb);C=np.where(ns['over']|~G['ok']|(G['P_fac']>ns['P_DC_MAX']),np.inf,G['cost']);red=C.min(axis=3);a=ns['plan'](red);assert a is not None;k,g=a;s=C.argmin(3)[ns['H'],k,g];idx=(ns['H'],k,g,s);cost=float(C[idx].sum());valid=np.isfinite(C);shape=C.shape
  broadcast=lambda x:np.broadcast_to(x,shape)
  get=lambda key:broadcast(G[key])
  mx=lambda x:float(np.max(np.abs(broadcast(x)[valid])))
  resid={'electric':mx(G['P_fac']-G['P_IT']-G['P_cool']-G['P_other']),'heat':mx(G['Q_plant']-G['Q_wet']-G['Q_dry']),'wet_reject':mx(G['Q_rej']-G['Q_wet']-G['P_ch_wet']-.93*G['P_cw_pump']),'water':mx(G['V_wd']-G['V_cons']-G['V_dis']),'chw':mx(G['Q_plant']-4180/3600*G['V_chw']*G['dT_chw']),'cw':mx(G['Q_rej']-4180/3600*G['V_cw']*G['dT_cw'])}
  row={'day':day,'water_model':w,'candidate_count':int(C.size),'feasible_actions':int(valid.sum()),'objective':cost,'stored_objective':ref[day][w],'objective_difference':cost-ref[day][w],'E_fac_MWh':float(get('P_fac')[idx].sum()/1000),'direct_water_m3':float(get('V_cons')[idx].sum()),'PUE':float(get('P_fac')[idx].sum()/get('P_IT')[idx].sum()),'max_balance_residual':resid,'max_T_convergence_all_feasible_K':float(np.max(get('conv_T')[valid])),'max_T_convergence_selected_K':float(np.max(get('conv_T')[idx])),'selected_active_tower_below_freeze':int(((get('Q_rej')[idx]>1e-6)&(get('T_cw')[idx]<0)).sum()),'candidate_active_tower_below_freeze':int((valid&(get('Q_rej')>1e-6)&(get('T_cw')<0)).sum()),'selected_dry_chiller_below_curve_range':int(((get('Qc_dry')[idx]>1e-6)&(tdb<12.7)).sum()),'seconds':time.perf_counter()-start,'schedule':{'batch_steps':k.tolist(),'training':g.tolist(),'wet_share':ns['SPLIT'][s].tolist(),'approach':get('app_req')[idx].tolist()}}
  if w==0:
   robust=valid&(get('Qc_wet')<=.75*get('cap_ch_wet')+1e-9)&(get('Qc_dry')<=.75*get('cap_ch_dry')+1e-9);R=np.where(robust,C,np.inf);rr=ns['plan'](R.min(3));f={'day':day,'nominal_cost':cost,'robust_feasible':rr is not None,'nominal_actions_failing_capacity_screen':int((valid&~robust).sum()),'nominal_selected_hours_failing':int((~robust[idx]).sum())}
   if rr is not None:
    rk,rg=rr;rs=R.argmin(3)[ns['H'],rk,rg];ri=(ns['H'],rk,rg,rs);f.update(robust_cost=float(R[ri].sum()),premium_pct=100*(R[ri].sum()/cost-1))
   res['faults'].append(f)
  res['results'].append(row);print(day,w,cost,row['objective_difference'],row['max_T_convergence_all_feasible_K'],flush=True)
  (ROOT/'native_results.json').write_text(json.dumps(res,indent=2,default=lambda x:x.tolist() if isinstance(x,np.ndarray) else float(x))+'\n')
