"""Use actual canonical action-grid generation for a checkout, including C3/W0/W4.
Not executed in the independent audit; needs canonical Python dependencies and lookup tables.
Run from repository root: python independent_reference_audit/solver_benchmark/native_full.py --real --all
Omit --real for canonical synthetic days. Default runs REF only; --all runs all combos.
"""
import benchmark as b, pathlib, os, sys, json, numpy as np, time
root=pathlib.Path.cwd();p=root/'PUE/SPECpower_full_suite_bundle/cooling_sim.py';source=p.read_text().split('# Simulate and store results (Sim_figs/*.csv)',1)[0]
assert 'def solve(' in source
all_models='--all' in sys.argv;sys.argv=[a for a in sys.argv if a!='--all'];os.chdir(p.parent);sys.path.insert(0,str(p.parent));ns={'__name__':'benchmark_native','__file__':str(p)};exec(compile(source,str(p),'exec'),ns)
results=[]
for day in ns['DAYS']:
 tdb,twb=ns['use'](day)
 for mp,mw,mc in ns['COMBOS'] if all_models else [ns['REF_M']]:
  start=time.perf_counter();G=ns['flows'](ns['xg'],ns['gg'],ns['sg'],mp,mw,mc,tdb,twb,ns['C_SCARCE']);c=np.where(ns['over']|~G['ok']|(G['P_fac']>ns['P_DC_MAX']*(1-ns['pm']('P_fac'))),np.inf,G['cost']);bounds=tuple(ns[k] for k in ['LO','HI','LO_T','HI_T']);red=c.min(3);row={'day':day,'combo':[mp,mw,mc],'grid_seconds':time.perf_counter()-start,'runs':{}}
  for method in ['DP','HiGHS']+(['Gurobi'] if b.gp else []):
   try:row['runs'][method]=b.solve(red,bounds,method,limit=60)
   except Exception as e:row['runs'][method]={'status':'error','message':str(e)}
  results.append(row);print(day,mp,mw,mc,[(k,v['status'],v.get('objective')) for k,v in row['runs'].items()],flush=True)
  (root/'independent_reference_audit/solver_benchmark/native_full_results.json').write_text(json.dumps({'gurobi':b.gurobi,'results':results},indent=2,allow_nan=False)+'\n')
