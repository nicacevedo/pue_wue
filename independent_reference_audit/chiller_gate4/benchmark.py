"""Transcribed catalog ratings, conditional interpolation tests, native C3 candidate replay.
Run with sibling cooling_gates and cooling_gate3 directories and precomputed Braun tables.
No claim of field validation; part-load curves borrowed, not OEM measured.
"""
import numpy as np,pandas as pd,os,sys,pathlib,json
root=pathlib.Path(__file__).resolve().parent;prev=root.parent/'cooling_gates';os.chdir(prev)
source=prev/'canonical_prefix.py';raw=source.read_bytes();h=2166136261
for b in raw:h=((h^b)*16777619)&0xffffffff
assert h==585215259 and len(raw)==19914
ns={'__name__':'chiller_gate4','__file__':str(source)};sys.argv=[str(source)];exec(compile(raw,str(source),'exec'),ns)
# Gree LSBLG380HE/Nb(-M), ECWT, kW duty/input pairs.
wx=np.array([4,5,6,7,8,9,11,13,15]);wy=np.array([18,20,25,28,30,32,35]);w=np.array([
[373,52.6,366,53.1,349,55.5,337,57.7,330,59.6,321,61.7,309,65.4],
[389,53,381,53.5,363,56,351,58.2,343,60.1,335,62.2,322,66],
[404,53.3,397,53.9,378,56.4,366,58.7,358,60.6,349,62.8,336,66.6],
[421,53.7,413,54.3,393,56.9,381,59.2,372,61.1,364,63.3,350,67.2],
[437,54,430,54.6,409,57.3,396,59.7,388,61.7,379,63.9,365,67.8],
[455,54.3,447,55,426,57.8,412,60.2,403,62.2,394,64.4,380,68.4],
[491,54.9,482,55.7,460,58.6,446,61.1,436,63.2,426,65.5,411,69.5],
[529,55.5,520,56.3,496,59.4,481,62.1,470,64.2,460,66.5,444,70.6],
[569,56,559,56.9,534,60.2,518,63,507,65.1,495,67.6,478,71.7]]).reshape(9,7,2)
# TICA TAS340BH family correction factors; standard 5–48 C mechanical envelope.
ax=np.array([5,7,9,12,15,20]);ay=np.array([5,10,15,20,25,30,35,40,48]);a=np.array([
[1.06,.72,1.08,.73,1.09,.71,1.09,.78,1.04,.84,.99,.90,.93,.97,.87,1.01,.80,1.08],
[1.14,.75,1.16,.76,1.17,.74,1.16,.81,1.11,.87,1.06,.93,1,1,.94,1.04,.87,1.11],
[1.21,.78,1.23,.79,1.24,.77,1.23,.84,1.18,.90,1.13,.96,1.07,1.03,1.01,1.07,.94,1.14],
[1.28,.81,1.30,.82,1.31,.80,1.30,.87,1.25,.93,1.20,.99,1.14,1.06,1.08,1.10,1.01,1.17],
[1.35,.84,1.37,.85,1.38,.83,1.37,.90,1.32,.96,1.27,1.02,1.21,1.09,1.15,1.13,1.08,1.20],
[1.40,.88,1.43,.89,1.44,.87,1.42,.94,1.38,1,1.32,1.06,1.26,1.13,1.20,1.17,1.13,1.24]]).reshape(6,9,2)*[340,105]
# Multistack SCW210, original leaving condenser water 30/35/37/40/45 C,
# converted to entering using specified 5 K rise, compressor power only.
mx=np.array([6,7,8,10,12]);my=np.array([25,30,32,35,40]);m407=np.array([
[190.8,40.8,198.2,41.1,205.8,41.4,221.7,42.2,238.5,43],
[177.9,45,185.1,45.2,192.2,45.2,207.4,46.1,223.4,46.8],
[172.5,46.8,179.4,47.1,186.6,47.1,201.4,47.9,217.2,48.5],
[164.2,49.9,170.9,50.1,177.9,50.3,192.3,50.8,207.6,51.3],
[149.6,55.5,156,55.7,162.7,55.9,176.4,56.3,191,56.7]]).reshape(5,5,2).transpose(1,0,2)
m134=np.array([
[165.9,32.5,173,32.8,180.4,33.1,195.8,33.7,212.2,34.4],
[155.9,35.6,162.6,35.9,169.7,36.2,184.4,36.8,200.1,37.5],
[151.6,37,158.3,37.3,165.2,37.6,179.7,38.2,195.1,38.9],
[145.1,39.2,151.6,39.5,158.3,39.8,172.3,40.4,187.2,41.1],
[133.9,43.3,140,43.6,146.3,43.9,159.5,44.5,173.7,45.1]]).reshape(5,5,2).transpose(1,0,2)
def row(x,z,target=12):return np.array([[np.interp(target,x,z[:,j,k]) for k in range(2)] for j in range(z.shape[1])])
wr=row(wx,w);ar=row(ax,a)
def cross(x,y,z):
 errors=[]
 for dim,grid in [(0,x),(1,y)]:
  v=z if dim==0 else z.transpose(1,0,2)
  for i in range(1,len(grid)-1):
   p=v[i-1]+(v[i+1]-v[i-1])*(grid[i]-grid[i-1])/(grid[i+1]-grid[i-1]);errors.extend(zip(v[i],p))
 act,pred=np.array(errors).transpose(1,0,2);return dict(n=len(act),WAPE_pct=(100*np.abs(act-pred).sum(0)/act.sum(0)).tolist())
def compare(x,y,z,t):
 X,Y=np.meshgrid(x,y,indexing='ij');cs=ns['curve_set'](t);yc=np.clip(Y,*cs['y']);biq=ns['biq'];xa,ya=cs['ahri'];ref=ns['COP_REF'][t]
 cop=ref*biq(cs['eirft'],xa,ya)/biq(cs['eirft'],X,yc);pred=z[:,:,0]/cop
 def metric(mask):return dict(n=int(mask.sum()),power_WAPE_pct=float(100*np.abs(pred[mask]-z[:,:,1][mask]).sum()/z[:,:,1][mask].sum())) if mask.any() else dict(n=0)
 return {'all':metric(np.ones(X.shape,bool)),'at12':metric(X==12),'low_at12':metric((X==12)&(Y<12.7)),'original_native_domain':int(((X>=cs['x'][0])&(X<=cs['x'][1])&(Y>=cs['y'][0])&(Y<=cs['y'][1])).sum())}
cat={}
for name,x,y,z,t in [('Gree380',wx,wy,w,'tower'),('TICA340',ax,ay,a,'air'),('SCW210_R407c',mx,my,m407,'tower'),('SCW210_R134a',mx,my,m134,'tower')]:
 cat[name]={'raw_n':len(x)*len(y),'CHWS':x.tolist(),'sink':y.tolist(),'rating12':row(x,z).tolist(),'interpolation_check':cross(x,y,z),'legacy_comparison':compare(x,y,z,t)}
(root/'catalog_results.json').write_text(json.dumps(cat,indent=2)+'\n')
print(json.dumps(cat),flush=True)
R=pd.read_csv(root.parent/'cooling_gate3/historical_inputs.csv');fit=lambda v,ref:ref.min()+np.ptp(ref)*(v-v.min())/np.ptp(v);R['web']=fit(R.cpu_util_bitbrains,ns['BASE']);R['inf']=fit(R.gpu_tokens_per_h,ns['Q_INF']);ns['DAYS'].update({f'2024-05-{13+i}':(g.T_db_C.values,g.T_wb_C.values,g.lbmp_USD_per_kWh.values+.06,g.web.values,g.inf.values) for i in range(5) for g in [R.iloc[24*i:24*(i+1)]]})
oldcap,oldch=ns['cap_ratio'],ns['chiller'];results=[]
for variant in ['legacy','catalog_linear','catalog_borrowed_PLR','catalog_109kW_6pct_reserve']:
 reserve=.94 if 'reserve' in variant else 1.;airpower=109/105 if '109' in variant else 1.
 def full(t,T):
  y,z=(wy,wr) if t=='tower' else (ay,ar);return np.interp(T,y,z[:,0])*reserve,np.interp(T,y,z[:,1])*(airpower if t=='air' else 1.)
 def cap(t,T):return ns['N_CH']*full(t,T)[0]/ns['CAPS'][t]
 def ch(t,Q,c,mc,tcd=None):
  q,p=full(t,tcd)
  if variant=='catalog_linear':return Q*p/q
  k=ns['curve_set'](t);lo=k['plr_lo'];f=lambda r:ns['quad'](k['eirfplr'],r)/ns['quad'](k['eirfplr'],1.)
  need=np.clip(np.ceil(Q/q-1e-9),1,ns['N_CH']);best=np.full(np.broadcast(Q,q).shape,np.inf)
  for n in range(1,ns['N_CH']+1):
   r=Q/(n*q);P=n*p*f(np.maximum(r,lo))*np.minimum(r/lo,1.);best=np.where(n>=need,np.minimum(best,P),best)
  return np.where(Q>1e-9*q,best,0.)
 ns['cap_ratio'],ns['chiller']=(oldcap,oldch) if variant=='legacy' else (cap,ch)
 for day in ns['DAYS']:
  db,wb=ns['use'](day);V=[];Gs=[];n_valid=0;n_invalid=0;low_supported=0
  for mode in [0.,4.]:
   G=ns['flows'](ns['xg'],ns['gg'],ns['sg'],3,0,3,db,wb,mode=mode);ok=~ns['over']&G['ok']&(G['P_fac']<=ns['P_DC_MAX']);T=db[:,None,None,None];tw=np.maximum(G['T_cw'],ns['TW_MIN']);wet=G['Qc_wet']>1e-6;dry=G['Qc_dry']>1e-6
   if variant!='legacy':
    admissible=~(wet&((tw<18)|(tw>35)))&~(dry&((T<5)|(T>48)))
    n_invalid+=int((ok&~admissible).sum());ok=ok&admissible
   n_valid+=int(ok.sum());low_supported+=int((ok&dry&(T<12.7)).sum());V.append(np.where(ok,G['cost'],np.inf));Gs.append(G)
  C=np.minimum(*V);s=ns['plan'](C.min(3));out=dict(variant=variant,day=day,feasible=s is not None,candidates=int(2*C.size),valid_modes=n_valid,domain_rejected=n_invalid,valid_low_ambient_mechanical_modes=low_supported)
  if s is not None:
   k,g=s;j=C.argmin(3)[ns['H'],k,g];idx=(ns['H'],k,g,j);m=V[1][idx]<V[0][idx]
   get=lambda key:np.where(m,np.broadcast_to(Gs[1][key],C.shape)[idx],np.broadcast_to(Gs[0][key],C.shape)[idx]);wet=get('Qc_wet')>1e-6;dry=get('Qc_dry')>1e-6;tw=np.maximum(get('T_cw'),ns['TW_MIN']);it=get('P_IT').sum();pf=get('P_fac').sum();water=get('V_cons').sum();out.update(cost=float(C[idx].sum()),energy_MWh=float(pf/1000),water_m3=float(water),PUE=float(pf/it),WUE=float(1000*water/it),train_hours=int(g.sum()),cpu_steps=int(k.sum()),wet_hours=int(wet.sum()),dry_hours=int(dry.sum()),dry_low_hours=int((dry&(db<12.7)).sum()),dry_DB_min=float(db[dry].min()) if dry.any() else None,wet_ECWT_range=[float(tw[wet].min()),float(tw[wet].max())] if wet.any() else None,wet_max_load_fraction=float(np.max(get('Qc_wet')/np.maximum(get('cap_ch_wet'),1e-12))),dry_max_load_fraction=float(np.max(get('Qc_dry')/np.maximum(get('cap_ch_dry'),1e-12))),maxT_resid=float(get('conv_T').max()),max_heat_resid=float(np.max(np.abs(get('Q_plant')-get('Q_wet')-get('Q_dry')))),max_water_resid=float(np.max(np.abs(get('V_wd')-get('V_cons')-get('V_dis')))),max_power_resid=float(np.max(np.abs(get('P_fac')-get('P_IT')-get('P_cool')-get('P_other')))))
  results.append(out);(root/'replay_results.json').write_text(json.dumps(results,indent=2)+'\n');print(variant,day,out['feasible'],out.get('cost'),out.get('dry_DB_min'),flush=True)
