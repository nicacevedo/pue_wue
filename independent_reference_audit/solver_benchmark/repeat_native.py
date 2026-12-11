import native_replay as n,benchmark as b,numpy as np,json,pathlib
out=[]
for day,mc in [('hot-dry',1),('mild',2),('cold',2)]:
 c,w,p,B=n.native(day,mc=mc);red=c.min(3);d=[b.solve(red,B,'DP') for _ in range(3)];h=[b.solve(red,B,'HiGHS',limit=5) for _ in range(3)];f=b.solve(c,B,'HiGHS',limit=8);opt=d[0]['objective'];s={'day':day,'mc':mc,'valid_reduced':int(np.isfinite(red).sum()),'valid_full':int(np.isfinite(c).sum()),'dp_median':float(np.median([r['seconds'] for r in d])),'highs_median':float(np.median([r['seconds'] for r in h])),'dp_repeats':[r['seconds'] for r in d],'highs_repeats':[r['seconds'] for r in h],'highs_statuses':[r['status'] for r in h],'full':{k:v for k,v in f.items() if k!='actions'},'max_reduced_obj_error':max(abs(r['objective']-opt) for r in h),'full_obj_error':None if f['objective'] is None else f['objective']-opt};out.append(s);print(s,flush=True)
pathlib.Path(__file__).with_name('native_repeat_results.json').write_text(json.dumps(out,indent=2)+'\n')
