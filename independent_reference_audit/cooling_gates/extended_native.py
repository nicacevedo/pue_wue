"""Extend canonical replay to P1/P2 and all 16 approach/mode combinations for P3-W0.
Use regenerated tables; compare independent fixed-mode enumeration vs canonical reduction.
"""
from pathlib import Path
exec(Path(__file__).with_name('native_replay.py').read_text().split('rng=np.random.default_rng')[0])
ref={'hot-dry':[[7093.403007898291,6901.305237346964,7044.858692492487,7046.795293333161,7032.099833561775],[6860.639227361753,6677.578691677445,6821.469298996607,6817.517877299284,6800.406073076145]],'hot-humid':[[6978.9877382140185,6918.237753964176,6996.97625612326,6981.005508443693,6957.679521030373],[6755.986122990304,6695.762250149308,6774.619276742926,6757.779222966599,6735.065015916879]],'mild':[[6296.532371670704,6270.7686123437215,6269.252375195366,6272.277941279828,6268.05678766922],[6124.627394298814,6099.980421034987,6098.768579880746,6100.733278067039,6096.539683626494]],'shoulder':[[6617.650776203291,6577.4833775342895,6603.499927336225,6596.700926147816,6586.550455075074],[6416.979644591839,6380.040098324266,6406.381248872638,6396.895638104934,6386.895803732737]],'cold':[[5658.240074401148,5693.631982155452,5643.451894814555,5664.38332014071,5667.133610857921],[5504.118533207278,5535.3290721595895,5485.467748139846,5509.356175128238,5512.510392548929]]}
res={'p1p2':[],'joint':[],'additional_tables':[]}
def cost(G):return np.where(ns['over']|~G['ok']|(G['P_fac']>ns['P_DC_MAX']),np.inf,G['cost'])
def opt(C):
 a=ns['plan'](C.min(3));return None if a is None else float(C[ns['H'],*a,C.argmin(3)[ns['H'],*a]].sum())
def save(): (ROOT/'extended_results.json').write_text(json.dumps(res,indent=2)+'\n')
for day in ns['DAYS']:
 db,wb=ns['use'](day)
 for p in [1,2]:
  for w in range(5):
   G=ns['flows'](ns['xg'],ns['gg'],ns['sg'],p,w,3,db,wb);C=cost(G);o=opt(C);r={'day':day,'p':p,'w':w,'objective':o,'stored':ref[day][p-1][w],'difference':o-ref[day][p-1][w],'candidates':int(C.size),'feasible':int(np.isfinite(C).sum())};res['p1p2'].append(r);save()
 print(day,'P1/P2 complete',flush=True)
apps=(2.,3.,4.,5.,6.,7.,8.,10.);rng=np.random.default_rng(561);err=np.zeros(3)
for floor in [18.,10.5]:
 for app in apps:
  if app==4:continue
  a=table(ns['BR_L'],ns['BR_DB'],ns['BR_WB'],*cal,floor,app);name='Sim_figs/braun_table_setpoint_fmin0.30'+('' if floor==18 else '_floor10.5')+f'_app{app:.0f}_wb1.npy';np.save(name,a)
  for _ in range(8):
   i,j,k=[int(rng.integers(0,len(ns[x]))) for x in ['BR_L','BR_DB','BR_WB']];l,d,w=ns['BR_L'][i],ns['BR_DB'][j],min(ns['BR_WB'][k],ns['BR_DB'][j]-.1);e,f,t=braun_hour(l*1600,d,w,1.25,'setpoint',cal,setpoint=max(w+app,floor),flow_frac=max(.3,l),full=True);err=np.maximum(err,abs(a[:,i,j,k]-[e/(l*1600),f,t]))
  res['additional_tables'].append({'floor':floor,'app':app,'cells':int(a[0].size),'finite':bool(np.isfinite(a).all())});save()
res['additional_table_scalar_max_error']=err.tolist();assert max(err)<1e-7
ns['APP_OPTS']=apps
for day in ns['DAYS']:
 db,wb=ns['use'](day);G=ns['flows'](ns['xg'],ns['gg'],ns['sg'],3,0,3,db,wb);C=cost(G);best=np.full(C.shape,np.inf);n=0;valid=0
 for app in apps:
  for mode in [0. if app==4 else -app,app]:
   F=ns['flows'](ns['xg'],ns['gg'],ns['sg'],3,0,3,db,wb,mode=mode);v=cost(F);best=np.minimum(best,v);n+=v.size;valid+=np.isfinite(v).sum()
 both=np.isfinite(best)&np.isfinite(C);o=opt(C);ob=opt(best);r={'day':day,'mode_candidates':int(n),'feasible_mode_candidates':int(valid),'reduced_objective':o,'enumerated_objective':ob,'objective_diff':o-ob,'feasibility_disagreements':int(np.count_nonzero(np.isfinite(best)!=np.isfinite(C))),'max_finite_action_cost_diff':float(np.max(np.abs(best[both]-C[both])))};res['joint'].append(r);save();print('joint',r,flush=True)
