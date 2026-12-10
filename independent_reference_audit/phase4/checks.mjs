// Node.js (no dependencies). Run from repository root: node independent_reference_audit/phase4/checks.mjs
import fs from 'node:fs';
const manifest={
  "weather": {
    "path": "PUE/SPECpower_full_suite_bundle/Real Traces for Simulation/historical_inputs_2024.csv",
    "blob": "a67cce7e037c10de14f7a1d84186939983ce2e63"
  },
  "mix": {
    "path": "PUE/SPECpower_full_suite_bundle/Real Traces for Simulation/nyiso_fuel_mix_2024-05-13_17.csv",
    "blob": "71551d6fad79d3ee3b2482966451d8b6220d46bf"
  },
  "cpu": {
    "path": "PUE/SPECpower_full_suite_bundle/SPECpower_cohort.csv",
    "blob": "0b476f1465d2946eb2e145206d2fd160443f1cd3"
  },
  "gpu": {
    "path": "PUE/SPECpower_full_suite_bundle/external_gpu_power_benchmark/aggregation_results/mfu_aggregated_per_config_A100.csv",
    "blob": "f3233f70580056363e4cb9cba89115614d6345f9"
  },
  "cool": {
    "path": "PUE/SPECpower_full_suite_bundle/ZenodoData/cc_out_measurements.csv",
    "blob": "b8d9bef9d8348bd5fd5a0c75296cceee49ebc10f"
  },
  "catalog": {
    "path": "PUE/SPECpower_full_suite_bundle/equipment_curves/chillers_idf_summary.csv",
    "blob": "0d51a2a52ce9e97331857359cc60c0b17f2a94d7"
  },
  "domain": {
    "path": "PUE/SPECpower_full_suite_bundle/my_docs_md/ResearchRegistry/2026-12-10/LB03_equipment_joint_repair/domain_demand.csv",
    "blob": "2fc65b7f043fd825d6db2947dccc185675cab224"
  },
  "offsite": {
    "path": "PUE/SPECpower_full_suite_bundle/Offsite_figs/datacenter_days.csv",
    "blob": "54916c64fb291ef29b7ba087d1836e2467a43c98"
  },
  "balance": {
    "path": "PUE/SPECpower_full_suite_bundle/Sim_figs/test/cooling_sim_balance_checks.csv",
    "blob": "81c25dbc76ee7fe74e43d73a9fa23a9f7ec35f61"
  },
  "abl": {
    "path": "PUE/SPECpower_full_suite_bundle/Tradeoff_figs/ablation_summary.csv",
    "blob": "4abc70dbcef872dcb54b146fc3771a1ea9ccef97"
  }
};
const data=Object.fromEntries(Object.entries(manifest).map(([k,v])=>[k,fs.readFileSync(v.path,'utf8')]));
function run(data){
 function parse(t){let rows=[],row=[],v="",q=false;for(let i=0;i<t.length;i++){let c=t[i];if(c==='"'){if(q&&t[i+1]==='"'){v+='"';i++}else q=!q}else if(!q&&(c===","||c==="\n")){row.push(v.replace(/\r$/,""));v="";if(c==="\n"){rows.push(row);row=[]}}else v+=c}if(v||row.length){row.push(v);rows.push(row)}let h=rows.shift();return rows.filter(r=>r.length===h.length).map(r=>Object.fromEntries(h.map((k,i)=>[k,r[i]])))}
 const D=Object.fromEntries(Object.entries(data).map(([k,v])=>[k,parse(v)]));
 const n=(x,k)=>x[k]===""||x[k]===undefined?NaN:Number(x[k]),sum=a=>a.reduce((s,x)=>s+x,0),avg=a=>sum(a)/a.length,range=a=>[Math.min(...a),Math.max(...a)],group=(a,f)=>{let g={};for(const x of a)(g[f(x)]??=[]).push(x);return g},stats=(a,b)=>({n:a.length,MAE:avg(a.map((v,i)=>Math.abs(v-b[i]))),WAPE_pct:100*sum(a.map((v,i)=>Math.abs(v-b[i])))/sum(a.map(Math.abs)),bias:avg(a.map((v,i)=>b[i]-v))});
 function regress(x,y){const k=x[0].length,a=Array.from({length:k},(_,i)=>Array.from({length:k+1},(_,j)=>sum(x.map((r,l)=>r[i]*(j===k?y[l]:r[j])))));for(let i=0;i<k;i++){let m=i;for(let j=i+1;j<k;j++)if(Math.abs(a[j][i])>Math.abs(a[m][i]))m=j;[a[m],a[i]]=[a[i],a[m]];let v=a[i][i];if(Math.abs(v)<1e-12)throw Error("singular");a[i]=a[i].map(x=>x/v);for(let j=0;j<k;j++)if(j!==i){let f=a[j][i];a[j]=a[j].map((v,l)=>v-f*a[i][l])}}return a.map(r=>r[k])}
 const dot=(a,b)=>sum(a.map((v,i)=>v*b[i]));
 const R={row_counts:Object.fromEntries(Object.entries(D).map(([k,v])=>[k,v.length]))};
 // A15: do not treat distinct catalog chillers as one interchangeable device; support requires both capacity and EIR curve bounds.
 const warm=D.catalog.filter(r=>[["x_lo","x_hi"],["ex_lo","ex_hi"]].every(([l,h])=>n(r,l)<=12&&n(r,h)>=12));
 const act=D.domain.filter(r=>r.active==="True");
 R.A15={water_catalog_records:D.catalog.length,warm_CHWS_records:warm.length,warm_support_by_sink:Object.fromEntries([13,18,22,25,28,32].map(t=>[t,warm.filter(r=>[["y_lo","y_hi"],["ey_lo","ey_hi"]].every(([l,h])=>n(r,l)<=t&&n(r,h)>=t)).length])),active_by_branch:Object.fromEntries(Object.entries(group(act,r=>r.branch)).map(([k,v])=>[k,{n:v.length,temp_plr_supported:v.filter(r=>r.new_temp_PLR_domain==="True").length,flow_validated:v.filter(r=>r.flow_validated==="True").length,sink_C:range(v.map(r=>n(r,"sink_C")))}]))};
 // A16: conditional dry branch thermal output from measured states; no independent thermal target, so only a reduced-order closure check.
 const dry=D.cool.filter(r=>["qdc","Tdc_in","Tdc_out","Tamb","wdc"].every(k=>Number.isFinite(n(r,k)))&&n(r,"qdc")>0&&n(r,"Tdc_in")>n(r,"Tamb")&&n(r,"wdc")>0);
 const dq=r=>4.18*1000*n(r,"qdc")/3600*(n(r,"Tdc_in")-n(r,"Tdc_out"));
 const dx=r=>4.18*1000*n(r,"qdc")/3600*(n(r,"Tdc_in")-n(r,"Tamb"));
 const drypred=[];for(const r of dry){let train=dry.filter(s=>s.date!==r.date);const c=regress(train.map(s=>[dx(s)]),train.map(dq));const f=regress(train.map(s=>[dx(s),dx(s)*n(s,"wdc")/100]),train.map(dq));drypred.push({date:r.date,actual:dq(r),constant_effectiveness:dot(c,[dx(r)]),fan_dependent:dot(f,[dx(r),dx(r)*n(r,"wdc")/100]),effectiveness:dq(r)/dx(r)})}
 R.A16={n:dry.length,distinct_dates:new Set(dry.map(r=>r.date)).size,effectiveness_range:range(drypred.map(r=>r.effectiveness)),constant:stats(drypred.map(r=>r.actual),drypred.map(r=>r.constant_effectiveness)),fan_dependent:stats(drypred.map(r=>r.actual),drypred.map(r=>r.fan_dependent)),rows:drypred};
 // A17: actual pump electricity is total minus combined cooler (dataset dictionary); near-constant flow cannot identify exponents.
 const pump=D.cool.map(r=>({flow:n(r,"qc"),power:n(r,"Ce")-n(r,"Ce_cc")})).filter(r=>Number.isFinite(r.power)&&r.flow>0&&r.power>=0);
 R.A17={n:pump.length,flow_m3h:range(pump.map(r=>r.flow)),power_kW:range(pump.map(r=>r.power)),flow_span_pct:100*(Math.max(...pump.map(r=>r.flow))-Math.min(...pump.map(r=>r.flow)))/avg(pump.map(r=>r.flow)),normalized_power_at_50pct_flow:{constant_head:0.5,half_static_head:0.3125,friction_only:0.125}};
 // A18: manufacturer net sensible capacity and rated fan power, manual Table 3-4, downflow, 24C/50% RH, 20 Pa ESP.
 const crah=[[100.1,4.69,25900],[104.9,4.42,24800],[111.6,4.8,26100],[123.9,4.99,31600],[132.2,5.65,33100],[139.9,5.83,35400],[150.6,7.38,39000],[153.4,6.4,36000],[164.9,7.13,38400]];
 const k=.4/(1.2*1.006*12*.65);
 R.A18={n:crah.length,legacy_kW_per_kW:k,catalog_ratio_range:range(crah.map(([q,p])=>p/q)),catalog_ratio_mean:avg(crah.map(([q,p])=>p/q)),conditional_comparison:stats(crah.map(r=>r[1]),crah.map(r=>k*r[0])),points:crah.map(([q,p,v])=>({net_sensible_kW:q,fan_kW:p,air_m3h:v,legacy_kW:k*q,ratio:p/q}))};
 // A19a: group holdout on normalized SPEC power; measured peak provided in both training and test (conditional).
 const cpuGroups=group(D.cpu,r=>r.result_id);
 const cpu=Object.values(cpuGroups).flatMap(rows=>{const peak=rows.find(r=>n(r,"target_pct")===100);if(!peak||!n(peak,"power_W"))return [];return rows.map(r=>({g:r.hardware_group,u:n(r,"actual_pct")/100,y:n(r,"power_W")/n(peak,"power_W")}))}).filter(r=>Number.isFinite(r.u)&&Number.isFinite(r.y));
 const cf=[u=>[1,u],u=>[1,u,u*u],u=>[1,Math.min(u,.1),Math.max(0,u-.1),Math.max(0,u-.1)**2]];
 const cp=cf.map(()=>[]);const cg=group(cpu,r=>r.g);for(const [g,test] of Object.entries(cg)){let tr=cpu.filter(r=>r.g!==g);for(let i=0;i<cf.length;i++){let c=regress(tr.map(r=>cf[i](r.u)),tr.map(r=>r.y));cp[i].push(...test.map(r=>({g,y:r.y,p:dot(c,cf[i](r.u))})))}} 
 R.A19_CPU={rows:cpu.length,servers:Object.keys(cpuGroups).length,hardware_groups:Object.keys(cg).length,models:cp.map((a,i)=>({model:["affine","quadratic","kink"][i],...stats(a.map(r=>r.y),a.map(r=>r.p)),group_WAPE_range:range(Object.values(group(a,r=>r.g)).map(v=>stats(v.map(r=>r.y),v.map(r=>r.p)).WAPE_pct))}))};
 // A19b: held out model_name, not random configurations; aggregate A100 board telemetry only, no prospective information guarantee.
 const gpu=D.gpu.map(r=>({g:r.model_name,y:n(r,"power_draw_watts_mean"),m:n(r,"mfu_percentage_mean")/100,u:n(r,"gpu_utilization_mean")/100,v:n(r,"memory_utilization_mean")/100})).filter(r=>r.g&&r.y>0&&[r.m,r.u,r.v].every(Number.isFinite));
 const gf=[r=>[1],r=>[1,r.m],r=>[1,r.u],r=>[1,r.m,r.u,r.v]];
 const gp=gf.map(()=>[]);for(const [g,test] of Object.entries(group(gpu,r=>r.g))){const tr=gpu.filter(r=>r.g!==g);for(let i=0;i<gf.length;i++){let c=regress(tr.map(gf[i]),tr.map(r=>r.y));gp[i].push(...test.map(r=>({g,y:r.y,p:dot(c,gf[i](r))})))}} 
 R.A19_GPU={rows:gpu.length,heldout_model_names:Object.keys(group(gpu,r=>r.g)),models:gp.map((a,i)=>({model:["mean","MFU","GPU_utilization","MFU_GPU_memory"][i],...stats(a.map(r=>r.y),a.map(r=>r.p)),group_WAPE_range:range(Object.values(group(a,r=>r.g)).map(v=>stats(v.map(r=>r.y),v.map(r=>r.p)).WAPE_pct))}))};
 // A20-A27: historical input audit + exact 20-of-24 binary preemptible proxy; constant 1 kWh incremental FACILITY energy per active hour, zero incremental onsite water by construction.
 const mix=new Map(D.mix.map(r=>[r.t,r]));
 const w=D.weather.map(r=>{let key=r.time_local.slice(0,19),m=mix.get(key);if(!m)throw Error("unmatched "+key);const fuels=["Dual Fuel","Hydro","Natural Gas","Nuclear","Other Fossil Fuels","Other Renewables","Wind"];let total=sum(fuels.map(f=>n(m,f)));if(!(total>0))throw Error("invalid mix");const gamma=(hyd,dual,renew)=>sum([n(m,"Dual Fuel")*dual,n(m,"Hydro")*hyd,n(m,"Natural Gas")*.795,n(m,"Nuclear")*2.309,n(m,"Other Fossil Fuels")*1.817,n(m,"Other Renewables")*renew])/total;return {key,price:n(r,"price_USD_per_kWh"),wholesale:n(r,"lbmp_USD_per_kWh"),db:n(r,"T_db_C"),wb:n(r,"T_wb_C"),water:gamma(22.675,.795,0),hydro0:gamma(0,.795,0),dual_oil:gamma(22.675,1.363,.757),adder:n(r,"price_USD_per_kWh")-n(r,"lbmp_USD_per_kWh")}});
 const days=Object.values(group(w,r=>r.key.slice(0,10)));
 R.A21_A23={matched_hours:w.length,extra_mix_rows:D.mix.length-w.length,unique_weather_keys:new Set(w.map(r=>r.key)).size,invalid_wb:w.filter(r=>r.wb>r.db).length,db_range:range(w.map(r=>r.db)),wb_range:range(w.map(r=>r.wb)),price_range:range(w.map(r=>r.price)),wholesale_range:range(w.map(r=>r.wholesale)),adder_range:range(w.map(r=>r.adder)),gamma_hydro_included:range(w.map(r=>r.water)),gamma_hydro_zero:range(w.map(r=>r.hydro0)),full_wet_screen_hours:w.filter(r=>r.wb+5<=12).length,full_dry_screen_hours:w.filter(r=>r.db+8<=12).length};
 const omissions=[];for(let a=0;a<24;a++)for(let b=a+1;b<24;b++)for(let c=b+1;c<24;c++)for(let d=c+1;d<24;d++)omissions.push([a,b,c,d]);
 const min=(a,key)=>a.reduce((x,y)=>y[key]<x[key]-1e-12?y:x);
 const daily=[];for(let i=0;i<days.length;i++){const d=days[i];if(d.length!==24)throw Error("day length");const totals=Object.fromEntries(["price","water","hydro0","dual_oil"].map(k=>[k,sum(d.map(r=>r[k]))]));
 const states=omissions.map(skip=>({skip,...Object.fromEntries(Object.keys(totals).map(k=>[k,totals[k]-sum(skip.map(h=>d[h][k]))]))}));
 const c=min(states,"price"),a=min(states,"water"),z=min(states,"hydro0"),o=min(states,"dual_oil");
 const sorted=states.slice().sort((a,b)=>a.price-b.price||a.water-b.water);let best=Infinity,front=[];for(const s of sorted)if(s.water<best-1e-10){front.push(s);best=s.water}
 const base=states.find(s=>s.skip.join(",")==="20,21,22,23");let forecast=null;if(i){const prev=days[i-1];const prevTotal=sum(prev.map(r=>r.water));const fp=omissions.map(skip=>({skip,f:prevTotal-sum(skip.map(h=>prev[h].water))}));const pick=min(fp,"f");const real=states.find(s=>s.skip.join(",")===pick.skip.join(","));forecast={skip:pick.skip,actual_water_L:real.water,regret_L:real.water-a.water,regret_pct:100*(real.water-a.water)/a.water}}
 daily.push({day:d[0].key.slice(0,10),cost_opt:c,water_opt:a,hydro_zero_opt:z,dual_oil_opt:o,fixed_first20:base,pareto_points:front.length,frontier:front.map(r=>({skip:r.skip,price:r.price,water:r.water})),forecast,water_regret_if_hydro0_schedule_L:z.water-a.water})
 }
 R.A20_A26_A27={schedules_per_day:omissions.length,days:daily,description:"20 active hours, all work available, preemptible, 1 kWh incremental facility per active hour, no capacity interaction or onsite water; generation attribution using NYISO fuel labels (Dual Fuel gas proxy, Other Renewables zero proxy), not EIA import-adjusted; prior-day water forecast fixed at start of day; exact enumeration."};
 R.A24={stored_balance_rows:D.balance.length,reported_pass_count:D.balance.filter(r=>r.pass==="True").length,qualification:"Stored simulator self-checks inspected, not re-executed. Not independent facility validation."};
 R.A25={stored_ablation_rows:D.abl.length,reported_feasible:D.abl.filter(r=>r.feas==="True").length,qualification:"Existing stored ablation results, no new full plant ablation."};
 R.offsite_sensitivity=D.offsite.map(r=>({day:r.day,total_central_L_per_IT_kWh:n(r,"on_cons")+n(r,"off_cons"),total_hydro_L_per_IT_kWh:n(r,"on_cons")+n(r,"off_cons_hydro"),hydro_factor_ratio:(n(r,"on_cons")+n(r,"off_cons_hydro"))/(n(r,"on_cons")+n(r,"off_cons"))}));
 return R;
}
const result=run(data);
fs.writeFileSync('independent_reference_audit/phase4/results_replay.json',JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify(result,null,2));
