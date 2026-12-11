"""Corrected presentation of the CoolingFidelity snapshot; does not change scores.
Run after README.md pipeline: python presentation_v2.py
Source functions are extracted from the archived scoring scripts, not reimplemented.
"""
from pathlib import Path
import ast, base64, html, json, hashlib
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.interpolate import LinearNDInterpolator, RegularGridInterpolator, interp1d
from scipy.optimize import least_squares, nnls, lsq_linear

R=Path(__file__).resolve().parent; O=R/'results'; OUT=R/'presentation_v2'; P=OUT/'plots'; T=OUT/'tables'
for folder in (P,T): folder.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':145,'figure.dpi':110})
DRY=['TICA','Daikin','Trane']; WET=['Gree','Multistack_R134a','Multistack_R407C','Zhang_York']

def load_functions(filename, names, env=None):
    """Reuse only function definitions and selected assignments, never replay loops."""
    tree=ast.parse((R/filename).read_text()); nodes=[]
    for node in tree.body:
        if isinstance(node,ast.FunctionDef) and node.name in names: nodes.append(node)
        elif isinstance(node,ast.Assign) and all(isinstance(x,ast.Name) and x.id in names for x in node.targets): nodes.append(node)
    ns=dict(globals()); ns.update(env or {})
    exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),str(R/filename),'exec'),ns)
    return ns

cn=load_functions('run.py',{'aircap','aire','airg','wcap','we','wg','vca','ve','vg','com','ep','bi','g','native','conditional','design','fit_predict'})
fit_predict=cn['fit_predict']; native=cn['native']; conditional=cn['conditional']
pts=pd.read_csv(O/'all_catalog_points.csv'); old_cur=pd.read_csv(O/'curve_values.csv')
z=pd.read_csv(R/'inputs/zhang_plr.csv'); r=z.PLR.to_numpy(); p=z.full_power_fraction.to_numpy(); c=r/p
plr=load_functions('extra.py',{'wg','vg','plr_models'},{'r':r,'p':p,'c':c})['plr_models']
dryfit=load_functions('extra.py',{'dryfit'})['dryfit']; wetfit=load_functions('almeria.py',{'predict'})['predict']
wl=load_functions('wet_literature.py',{'hs','tgrid','hgrid','merkel','proxy','fit'})
# Canonical IDs; distinguish calibration, capacity options, and technology, without changing equations.
base={'C4 local map':'C4-Map','C1/C2 constant':'C1 / C2 (overlap)','C3 wet VSD':'C3-Wet-VSD',
'E+ York vanes':'C-EnergyPlus-York-Vanes','E+ McQuay':'C-EnergyPlus-McQuay','E+ York':'C-EnergyPlus-York','E+ Trane':'C-EnergyPlus-Trane',
'COMNET scroll':'C-COMNET-Scroll','COMNET reciprocating':'C-COMNET-Reciprocating','COMNET screw':'C-COMNET-Screw',
'C3 legacy CAPFT':'C3 (legacy CAPFT)','C3 fixed-anchor CAPFT':'C3 (fixed-anchor CAPFT)',
'C-Thermo normalized loss shape':'C-Thermo (PLR-only loss shape)','C-Thermo full-load reduced':'C-Thermo (known Q)',
'Gordon-Ng simplified conditional':'C-Gordon-Ng (known Q)','Local power map':'C4-Map (PLR power map)',
'WaterSplit (conditional WB=DB-8)':'C-WaterSplit (assumed WB=DB−8)','Wang (nominal 510 kW)':'C-Wang (assumed nominal 510 kW)',
'Constant capacity screened':'E-Cap-Constant','Capacity poly 1':'E-Cap-Lin','Capacity poly 2':'E-Cap-Quad','Capacity poly 3':'E-Cap-Cubic',
'E5 fixed approach':'E5-Approach','Constant effectiveness':'E6-ConstantEffectiveness','Variable-flow conductance (prior)':'E6-VariableFlow (proxy)',
'Crossflow NTU fitted airflow proxy':'E7-NTU (airflow proxy)','Fixed wet approach':'E5-WetApproach','Constant wet effectiveness':'E6-WetEffectiveness',
'Variable-control wet conductance proxy':'E6-WetConductance (proxy)','Wet conductance proxy':'E6-WetConductance (proxy)',
'Reduced Merkel mean-cp counterflow':'E-Merkel (reduced)','YorkCalc':'E-YorkCalc','CoolTools':'E-CoolTools'}
for i,name in enumerate(['Constant','Lin','Quad','Cubic']):
    base[f'Fit {i}']='C-'+name; base[f'Direct COP fit {i}']='C-'+name; base[f'Inverse COP fit {i}']='C-Inv'+name

def label(n,target='COP'):
    for suffix,tag in [(' gain-fit',' [calibrated]'),(' native',' [native]')]:
        if n.endswith(suffix): return label(n[:-len(suffix)],target)+tag
    if target=='capacity_kW' and n.startswith('Fit '): return 'C-Cap-'+['Constant','Lin','Quad','Cubic'][int(n[-1])]
    if target=='capacity_kW' and n in ('C1','C2'): return n+' (constant capacity)'
    return base.get(n,n)

def tech(ds): return 'C-Dry' if ds in DRY else 'C-Wet'
def xname(ds,axis): return 'CHWS' if axis=='CHWS_C' else ('DB' if ds in DRY else 'ECWT')
def dname(ds): return ds.replace('_',' ')

def categorize(n):
    if n.endswith(' native'): return 'native'
    if n.startswith(('COMNET','E+')): return 'literature_calibrated'
    if n.startswith('Inverse'): return 'inverse_COP'
    return 'family_calibrated'

# All aggregate tables retain counts, original labels, and standardized labels.
for f in sorted(O.glob('*metrics.csv'))+sorted(O.glob('*common.csv'))+[O/'strict_common_support.csv',O/'capacity_boundary_stress.csv',O/'solhycool_near_matched_secant.csv',O/'almeria_default_correlation_design_check.csv']:
    if not f.exists(): continue
    a=pd.read_csv(f)
    if 'model' in a:
        a.insert(a.columns.get_loc('model')+1,'model_id',[label(n,t) for n,t in zip(a.model,a.get('target',pd.Series('COP',index=a.index)))])
    a.to_csv(T/f.name,index=False)

# Full matrices for each wet/dry technology, target, protocol and input. NaN remains NA.
matrices=[]
def matrix(name,df,value,datasets,protocol,kind,axis=None):
    if df.empty:return
    d=df.copy(); d['model_id']=[label(n,kind) for n in d.model]; d=d[d.dataset.isin(datasets)]
    if d.empty:return
    table=d.pivot(index='model_id',columns='dataset',values=value).reindex(columns=datasets)
    table.to_csv(T/(name+'.csv')); matrices.append((name,table,protocol))
    for metric in ['n','eligible','coverage_pct','sign_agreement_pct','sign_pct','MAE','RMSE','bias_pct','pearson']:
        if metric in d:
            d.pivot(index='model_id',columns='dataset',values=metric).reindex(columns=datasets).to_csv(T/(name+'_'+metric+'.csv'))
for group,ds in [('C-Dry',DRY),('C-Wet',WET)]:
    for file,protocol in [('prediction_metrics','model-specific support'),('prediction_common','common test records only'),('strict_common_metrics','same training/test domain')]:
        a=pd.read_csv(O/(file+'.csv'))
        for kind in ['COP','capacity_kW']:
            matrix(f'{group}_{kind}_{file}_WAPE',a[a.target==kind],'WAPE_pct',ds,protocol,kind)
    for file,protocol in [('sensitivity_metrics','model-specific support'),('sensitivity_common','common test intervals only'),('strict_common_sensitivity_metrics','same training/test domain')]:
        a=pd.read_csv(O/(file+'.csv'))
        for kind in ['COP','capacity_kW']:
            for ax in ['CHWS_C','sink_C']:
                matrix(f'{group}_{kind}_{xname(ds[0],ax)}_{file}_NRMSE',a[(a.target==kind)&(a.axis==ax)],'NRMSE_pct',ds,protocol,kind,ax)
    a=pd.read_csv(O/'conditional_power_metrics.csv');matrix(f'{group}_conditional_power_WAPE',a,'WAPE_pct',ds,'known cooling duty; not joint capacity/power prediction','COP')
    a=pd.read_csv(O/'conditional_thermo_metrics.csv');matrix(f'{group}_conditional_thermo_COP_WAPE',a,'COP_WAPE_pct',ds,'known cooling duty; different inputs','COP')

# Paired mapping and sensitivity plots. Numerical local derivatives use actual model
# evaluations, not derivatives of a coarse rendered line. Discontinuous slopes omitted.
manifest=[]; support=[]; samples=[]

def draw(section,dataset,key,title,subtitle,x,models,lo,hi,xlab,ylab,slab,ox=(),oy=(),obs_slopes=True,extra_note='',obs_label='Published ratings',scenario=False):
    x=np.asarray(x,float); ox=np.asarray(ox,float); oy=np.asarray(oy,float)
    order=np.argsort(ox); ox=ox[order];oy=oy[order]
    fig,axes=plt.subplots(1,2,figsize=(12,5.0)); left,right=axes
    fig.suptitle(title,fontsize=14,y=.97); fig.text(.5,.905,subtitle,ha='center',fontsize=9,color='#444444')
    lines=[]; labels=[]; missing=[]
    for n,y in models.items():
        y=np.asarray(y,float); yl=np.asarray(lo[n],float); yh=np.asarray(hi[n],float)
        step=1e-4 if xlab!='PLR' else 1e-6
        dl=(y-yl)/step;dr=(yh-y)/step;dy=(yh-yl)/(2*step)
        # A clipping or map-knot kink is not a classical derivative. Avoid crossing boundaries.
        dy[np.abs(dl-dr)>np.maximum(1e-4,.015*np.maximum(abs(dl),abs(dr)))]=np.nan
        valid=np.isfinite(y); count=int(valid.sum()); title_n=n
        support.append([section,dataset,key,n,count,len(x),'available' if count==len(x) else ('partial support' if count else 'not available on slice')])
        for xx,yy,dd in zip(x,y,dy): samples.append([section,dataset,key,n,xx,yy,dd])
        if not count: missing.append(n);continue
        line,=left.plot(x,y,lw=1.4,label=title_n);right.plot(x,dy,lw=1.4,color=line.get_color());lines.append(line);labels.append(title_n)
    if len(ox):
        dot=left.scatter(ox,oy,s=30,facecolors='white',edgecolors='black',zorder=15);lines.append(dot);labels.append(obs_label)
        if obs_slopes and len(ox)>1:
            delta=np.diff(ox);good=delta>0;mid=(ox[1:]+ox[:-1])/2; slope=np.diff(oy)[good]/delta[good]
            right.scatter(mid[good],slope,s=28,facecolors='white',edgecolors='black',zorder=15)
    for ax in axes:ax.set_xlabel(xlab);ax.grid(alpha=.18)
    left.set_ylabel(ylab);right.set_ylabel(slab);left.set_title('Mapping',fontsize=11);right.set_title('Local sensitivity',fontsize=11)
    note='Model derivatives: centered numerical evaluations; kinks/unsupported points omitted.'
    if len(ox)>1 and obs_slopes:note+=' Right-hand circles: observed interval secants, not exact derivatives.'
    if missing:note+='\nUnavailable on slice: '+', '.join(missing)+'.'
    if extra_note:note+='\n'+extra_note
    fig.legend(lines,labels,loc='lower center',bbox_to_anchor=(.5,.105),ncol=min(4,max(1,len(lines))),frameon=False,fontsize=8)
    fig.text(.02,.025,note,fontsize=7.5,va='bottom',wrap=True)
    fig.subplots_adjust(left=.075,right=.98,bottom=.30 if len(lines)>8 else .26,top=.84,wspace=.26)
    path=P/(section+'__'+dataset+'__'+key+'.png');fig.savefig(path);plt.close(fig)
    manifest.append({'section':section,'dataset':dataset,'file':path.name,'title':title,'note':subtitle+' | '+extra_note,'scenario':scenario})

for (ds,target,axis,fixed),group in old_cur.groupby(['dataset','target','axis','fixed'],sort=False):
    tr=pts[pts.dataset==ds].copy();dry=ds in DRY;col='CHWS_C' if axis=='CHWS_C' else 'sink_C';other='sink_C' if col=='CHWS_C' else 'CHWS_C';obs=tr[tr[other]==fixed].sort_values(col)
    x=np.sort(group[col].unique()); h=1e-4
    def ev(q):
        sx=q if col=='CHWS_C' else np.full_like(q,fixed); tx=q if col=='sink_C' else np.full_like(q,fixed)
        return fit_predict(tr,sx,tx,target,dry)
    y,lo,hi=ev(x),ev(x-h),ev(x+h)
    # Keep local interpolation within the catalog envelope; missing models explicitly recorded.
    for mode in ['family_calibrated','inverse_COP','literature_calibrated','native']:
        keys=[n for n in y if categorize(n)==mode]
        if not keys:continue
        # Fit0 and calibrated C1 are exact duplicate constants; retain scores in tables.
        if mode=='family_calibrated' and target=='COP' and 'Fit 0' in keys and 'C1 gain-fit' in keys: keys.remove('Fit 0')
        if mode=='family_calibrated' and target=='capacity_kW': keys=[n for n in keys if n not in ['C1 gain-fit','C2 gain-fit']]
        if mode=='inverse_COP' and 'Inverse COP fit 0' in keys:keys.remove('Inverse COP fit 0') # constant shape; table retained
        if not keys:continue
        names={n:label(n,target) for n in keys}; sel=lambda a:{names[n]:a[n] for n in keys}
        fixed_name=xname(ds,other); xa=xname(ds,col); yt='COP' if target=='COP' else 'Available capacity'
        note='Descriptive full-data fits; held-out errors are in tables. Native limits masked; no unsupported extrapolation scored.'
        if mode=='family_calibrated' and target=='COP':note+=' C-Constant fit overlaps calibrated C1.'
        draw(tech(ds),ds,f'{target}_{axis}_{mode}',f'{tech(ds)} · {dname(ds)} · {yt} vs {xa}',f'{mode.replace("_"," ")} | {fixed_name} = {fixed:g}°C | PLR = 1',x,sel(y),sel(lo),sel(hi),xa+' (°C)', 'COP (kW/kW)' if target=='COP' else 'Capacity (kW)',f'∂COP/∂{xa} (1/K)' if target=='COP' else f'∂capacity/∂{xa} (kW/K)',obs[col],obs[target],extra_note=note)
    # Conditional literature candidates are kept separate: no comparable score.
    if dry and target=='COP':
        def evc(q):
            sx=q if col=='CHWS_C' else np.full_like(q,fixed);tx=q if col=='sink_C' else np.full_like(q,fixed)
            return {label(n):v for n,v in conditional(sx,tx,np.ones_like(q)).items()}
        draw('Supplement',ds,f'conditional_{axis}',f'C-Dry · {ds} · conditional literature hypotheses',f'{xname(ds,other)} = {fixed:g}°C | nominal/full-load assumptions',x,evc(x),evc(x-h),evc(x+h),xname(ds,col)+' (°C)','COP (kW/kW)',f'∂COP/∂{xname(ds,col)} (1/K)',obs[col],obs.COP,extra_note='Unscored: WaterSplit uses assumed WB; Wang uses nominal 510 kW. Different load/temperature basis.')

# Zhang/York: same PLR function that produced the committed errors, including all inverse fits.
x=np.unique(np.r_[np.linspace(r.min(),1,301),r]); h=1e-6
pf=lambda xx:{label(n):v for n,v in plr(np.ones(len(r),bool),xx).items()}
# Verify distinct native PLR shapes and exact full-load anchor before plotting.
vals=pf(x);assert not np.allclose(vals['C3-Wet-VSD'],vals['C-EnergyPlus-York-Vanes']);assert all(abs(v[-1]-1)<1e-8 for v in vals.values())
for group,keys in [('direct_and_literature',[n for n in vals if not n.startswith('C-Inv')]),('inverse_and_literature',[n for n in vals if not n in ['C-Lin','C-Quad','C-Cubic']])]:
    pick=lambda a:{n:a[n] for n in keys}
    draw('C-Wet','Zhang_York','PLR_'+group,'C-Wet · Zhang/York · normalized COP vs PLR','Separate published PLR ratings; temperature conditions not established as 7/28°C',x,pick(vals),pick(pf(x-h)),pick(pf(x+h)),'PLR','COP / full-load COP','∂relative COP/∂PLR',r,c,extra_note='Descriptive all-rating fits. PLR-only C-Thermo is a constrained power polynomial; map interpolates power fraction.')

# Dry/wet pilot data: plot fixed-control component curves, not complete economizer EIR.
a=pd.read_csv(O/'solhycool_observed_boundaries.csv');active=a[(a.flow>0)&(a.fan>0)&(a.D>0)&(a.Q>=0)&(a.Q<=a.Cw*a.D)].copy();match=active[(active.fan==100)&(abs(active.flow-14)<.1)].copy();assert len(match)==2
for axis in ['D','DB','Tin']:
    fixT=float(match.Tin.mean());fixB=float(match.DB.mean())
    x=np.linspace(match.D.min(),match.D.max(),151) if axis=='D' else np.linspace(match[axis].min(),match[axis].max(),151)
    def e(q):
        d=q if axis=='D' else fixT-q if axis=='DB' else q-fixB
        te=pd.DataFrame({'D':d,'Cw':4180*14/3600,'fan_frac':1.});return {label(n):v for n,v in dryfit(active,te).items()}
    y,lo,hi=e(x),e(x-1e-4),e(x+1e-4); fixed='D = Tin − DB' if axis=='D' else f'Tin = {fixT:.2f}°C' if axis=='DB' else f'DB = {fixB:.2f}°C'
    draw('E-Dry','SOLhycool',f'capacity_{axis}','E-Dry · SOLhycool · dry heat rejection',f'Fan = 100%, water flow = 14 m³/h | {fixed}',x,y,lo,hi,axis+(' (K)' if axis=='D' else ' (°C)'),'Heat rejection (kW)',f'∂Q/∂{axis} (kW/K)',match[axis],match.Q,obs_slopes=axis=='D',obs_label='Two near-matched points',extra_note='Same-date controls approximately matched only; no independent partial derivative or branch EIR validation.')
    inv=lambda m:{n:np.divide(1,v,out=np.full_like(v,np.nan),where=v>0) for n,v in m.items()}
    draw('E-Dry','SOLhycool',f'EIR_scenario_{axis}','E-Dry · SOLhycool · assumed-power EIR scenario',f'Assume incremental P0 = 1 kW; fan = 100%, flow = 14 m³/h | {fixed}',x,inv(y),inv(lo),inv(hi),axis+(' (K)' if axis=='D' else ' (°C)'),'Scenario EIR (kW/kW)',f'∂EIR/∂{axis} (1/K)',extra_note='Not measured EIR. Derived 1/Q at fixed active power; no measured branch electrical boundary.',scenario=True)

al=pd.read_csv(O/'almeria_derived.csv'); near=pd.read_csv(O/'almeria_near_matched.csv'); wb0=float(near.WB.median())
for axis in ['WB','Tin']:
    x=np.linspace(near.WB.min(),near.WB.max(),151) if axis=='WB' else np.linspace(36.5,39.5,151)
    def ev(q):
        d=38-q if axis=='WB' else q-wb0;return {label(n):v for n,v in wetfit(al,pd.DataFrame({'D':d,'Cw':4180*12/3600,'f':.21})).items()}
    obs=near if axis=='WB' else near[abs(near.WB-wb0)<=1.5]
    draw('E-Wet','Almeria',f'component_{axis}','E-Wet · Almería · tower component heat rejection',f'Fan = 21%, water flow = 12 m³/h | '+('Tin = 38°C' if axis=='WB' else f'WB = {wb0:.2f}°C'),x,ev(x),ev(x-1e-4),ev(x+1e-4),axis+' (°C)','Tower duty (kW)',f'∂Q/∂{axis} (kW/K)',obs[axis],obs.Q,obs_slopes=False,obs_label='Near-matched observations',extra_note='No exact fixed-control observed slope; scatter is not a measured partial derivative. No HX or electrical boundary.')
# Merkel comparison only where the published airflow correlation is admitted (fan >=30%).
a=al[al.w_fan>=30].copy(); fan=float(a.w_fan.median()); flow=float(a.q.median());tin=float(a.Tin.median());wb0=float(a.WB.median()); ma=-.0014*fan**2+.1743*fan-.7251
funcs={'E-Merkel (reduced)':wl['merkel'],'E6-WetConductance (proxy)':wl['proxy']}; pars={n:wl['fit'](a,f) for n,f in funcs.items()}
for axis in ['WB','Tin']:
    x=np.linspace(a[axis].min(),a[axis].max(),151);x=x[x<tin] if axis=='WB' else x[x>wb0]
    def ev(q):
        t=q if axis=='Tin' else np.full_like(q,tin);w=q if axis=='WB' else np.full_like(q,wb0);te=pd.DataFrame({'Cw':4180*flow/3600,'D':t-w,'WB':w,'Tin':t,'ma':ma,'f':fan/100});return {n:f(te,pars[n]) for n,f in funcs.items()}
    draw('E-Wet','Almeria','Merkel_'+axis,'E-Wet · Almería · literature thermal component',f'Fan = {fan:.1f}%, flow = {flow:.2f} m³/h | '+(f'Tin = {tin:.2f}°C' if axis=='WB' else f'WB = {wb0:.2f}°C'),x,ev(x),ev(x-1e-4),ev(x+1e-4),axis+' (°C)','Tower duty (kW)',f'∂Q/∂{axis} (kW/K)',extra_note='Model-only conditional slice; no exact matching observations. Reduced Merkel vs proxy calibrated on 51 admitted states.')

pd.DataFrame(support,columns=['section','dataset','panel','model_id','finite_grid_points','grid_points','status']).to_csv(T/'plot_support.csv',index=False)
pd.DataFrame(samples,columns=['section','dataset','panel','model_id','x','mapping','local_derivative']).to_csv(T/'plot_values.csv',index=False)
(OUT/'plot_manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
# Self-contained HTML gallery: tables first, explicit sections and plot notes. Use relative image links
# for small repo copy; embedded version for one-file local viewing.
css='body{font:15px system-ui,sans-serif;max-width:1250px;margin:26px auto;padding:0 18px;color:#202124}h1{font-size:27px}h2{border-top:1px solid #ddd;padding-top:18px}h3{font-size:17px}img{max-width:100%;height:auto}table{border-collapse:collapse;font-size:12px}th,td{padding:6px 9px;border-bottom:1px solid #ddd;text-align:right}th:first-child,td:first-child{text-align:left}details{margin:13px 0}summary{cursor:pointer;font-weight:600}figure{margin:14px 0 26px}figcaption{font-size:12px;color:#555}nav a{margin-right:14px}p{line-height:1.5}.scroll{overflow-x:auto}'
intro='All original scores preserved. Figures are descriptive, local derivatives are numerical evaluations, and observed secants are finite-interval slopes. Catalog ratings are not field measurements. Native and calibrated curves separated. NA means unavailable, not zero. E-Dry/E-Wet pilots support thermal component comparisons, not measured complete EIR.'
def gallery(embed):
    body=['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Cooling fidelity v2</title><style>'+css+'</style><body><h1>Cooling model fidelity — corrected presentation</h1><p>'+intro+'</p><nav>']
    sections=['C-Dry','C-Wet','E-Dry','E-Wet','Supplement'];body.extend(f'<a href="#{g}">{g}</a>' for g in sections);body.append('</nav>')
    for g in sections:
        body.append(f'<h2 id="{g}">{g}</h2>')
        for name,df,protocol in matrices:
            if name.startswith(g+'_'):
                body.append(f'<details><summary>{html.escape(name)} — {html.escape(protocol)}</summary><div class="scroll">'+df.round(3).to_html(na_rep='NA')+'</div><p>See matching n, coverage and other metric CSVs in tables/.</p></details>')
        if g=='C-Wet':
            a=pd.read_csv(T/'zhang_plr_metrics.csv');body.append('<details open><summary>Zhang/York PLR metrics</summary><div class="scroll">'+a.drop(columns='model').round(3).to_html(index=False)+'</div></details>')
        if g.startswith('E-'):
            fs=['solhycool_capacity_metrics.csv','solhycool_near_matched_secant.csv'] if g=='E-Dry' else ['almeria_capacity_metrics.csv','almeria_literature_metrics.csv','almeria_default_correlation_design_check.csv']
            for f in fs:
                a=pd.read_csv(T/f)
                if 'heldout_campaign' in a:a=a[a.heldout_campaign=='pooled']
                body.append(f'<details open><summary>{f}</summary><div class="scroll">'+a.drop(columns='model',errors='ignore').round(3).to_html(index=False)+'</div></details>')
            body.append('<p><strong>Measured branch EIR:</strong> unavailable; no EIR prediction or derivative error claimed.</p>')
        for ds in dict.fromkeys(m['dataset'] for m in manifest if m['section']==g):
            body.append(f'<details><summary>{html.escape(dname(ds))}</summary>')
            for m in manifest:
                if m['section']!=g or m['dataset']!=ds:continue
                f=P/m['file'];url='data:image/png;base64,'+base64.b64encode(f.read_bytes()).decode() if embed else 'plots/'+f.name
                body.append(f'<figure><img loading="lazy" src="{url}" alt="{html.escape(m["title"])}"><figcaption>{html.escape(m["note"])}</figcaption></figure>')
            body.append('</details>')
    return ''.join(body)+'</body></html>'
(OUT/'gallery.html').write_text(gallery(False));(OUT/'gallery_standalone.html').write_text(gallery(True))
print(f'{len(manifest)} paired mapping/sensitivity figures, {len(list(T.glob("*.csv")))} CSV tables; all figures indexed.')
