// Node.js, no dependencies. Run from repository root; external CSV inputs need acquisition separately.
import fs from 'node:fs';
const manifest={
  "gpu_4070": {
    "repo": "nicacevedo/pue_wue",
    "path": "PUE/SPECpower_full_suite_bundle/external_gpu_power_benchmark/aggregation_results/mfu_aggregated_per_config_4070.csv",
    "ref": "d83a823df99773e772615a65cf7de3ed556b79e0",
    "blob": "e39e0b97578e5c8245cde3a58b021e19828034cb"
  },
  "gpu_A100": {
    "repo": "nicacevedo/pue_wue",
    "path": "PUE/SPECpower_full_suite_bundle/external_gpu_power_benchmark/aggregation_results/mfu_aggregated_per_config_A100.csv",
    "ref": "d83a823df99773e772615a65cf7de3ed556b79e0",
    "blob": "f3233f70580056363e4cb9cba89115614d6345f9"
  },
  "gpu_GPU06": {
    "repo": "nicacevedo/pue_wue",
    "path": "PUE/SPECpower_full_suite_bundle/external_gpu_power_benchmark/aggregation_results/mfu_aggregated_per_config_GPU06.csv",
    "ref": "d83a823df99773e772615a65cf7de3ed556b79e0",
    "blob": "f61ce1972bb91e95782c5785106de70d43553050"
  },
  "gpu_L4": {
    "repo": "nicacevedo/pue_wue",
    "path": "PUE/SPECpower_full_suite_bundle/external_gpu_power_benchmark/aggregation_results/mfu_aggregated_per_config_L4.csv",
    "ref": "d83a823df99773e772615a65cf7de3ed556b79e0",
    "blob": "d7c9797a0f4d8a99db3176f9d732b607b3971f97"
  },
  "gpu_L40": {
    "repo": "nicacevedo/pue_wue",
    "path": "PUE/SPECpower_full_suite_bundle/external_gpu_power_benchmark/aggregation_results/mfu_aggregated_per_config_L40.csv",
    "ref": "d83a823df99773e772615a65cf7de3ed556b79e0",
    "blob": "0c94b4904922da7c4b2ff8bf6335712f2c670485"
  },
  "gpu_MI210": {
    "repo": "nicacevedo/pue_wue",
    "path": "PUE/SPECpower_full_suite_bundle/external_gpu_power_benchmark/aggregation_results/mfu_aggregated_per_config_MI210.csv",
    "ref": "d83a823df99773e772615a65cf7de3ed556b79e0",
    "blob": "5cdcaffc8381b4d8ea297ec7c2b7e07bdcf71bf5"
  },
  "tower_Exp1": {
    "repo": "nicacevedo/pue_wue",
    "path": "AlmeriaCoolingTower/wct_pilot_plant_dataset/data/Exp1.csv",
    "ref": "d83a823df99773e772615a65cf7de3ed556b79e0",
    "blob": "b119a50e250d426d96b1520e32d07dd2d0aa062a"
  },
  "tower_Exp2": {
    "repo": "nicacevedo/pue_wue",
    "path": "AlmeriaCoolingTower/wct_pilot_plant_dataset/data/Exp2.csv",
    "ref": "d83a823df99773e772615a65cf7de3ed556b79e0",
    "blob": "cf7557e2de0ef1b008c8e1156d3625ee108a7ec6"
  },
  "tower_Exp3": {
    "repo": "nicacevedo/pue_wue",
    "path": "AlmeriaCoolingTower/wct_pilot_plant_dataset/data/Exp3.csv",
    "ref": "d83a823df99773e772615a65cf7de3ed556b79e0",
    "blob": "ce797fc5680228f2d3e6ee57a8f460f54bbb384c"
  },
  "tower_Complete": {
    "repo": "nicacevedo/pue_wue",
    "path": "AlmeriaCoolingTower/wct_pilot_plant_dataset/data/Complete.csv",
    "ref": "d83a823df99773e772615a65cf7de3ed556b79e0",
    "blob": "a1a9d5063fa5618a0e3464c5249536f22e04e91e"
  },
  "nrel_Air": {
    "repo": "M-D-Murphy/Data-Centre-Waste-Heat",
    "path": "HPCDC_Air_Monthly_Mean.csv",
    "ref": "main",
    "blob": "571d31f1845022e06751cbf8406295082654357e"
  },
  "nrel_Liquid": {
    "repo": "M-D-Murphy/Data-Centre-Waste-Heat",
    "path": "HPCDC_Liquid_Monthly_Mean.csv",
    "ref": "main",
    "blob": "c93cbeb9a6ffc6fa2cbe50a49c3bac10ec4dd1c8"
  },
  "sol": {
    "repo": "nicacevedo/pue_wue",
    "path": "PUE/SPECpower_full_suite_bundle/ZenodoData/cc_out_measurements.csv",
    "ref": "d83a823df99773e772615a65cf7de3ed556b79e0",
    "blob": "b8d9bef9d8348bd5fd5a0c75296cceee49ebc10f"
  }
};
const data=Object.fromEntries(Object.entries(manifest).map(([k,v])=>[k,fs.readFileSync(v.repo==="nicacevedo/pue_wue"?v.path:"independent_reference_audit/phase5/external_inputs/"+k+".csv",'utf8')]));
function run(data){
 function parse(t){let rows=[],r=[],v="",q=false;for(let c of t.replace(/^\uFEFF/,"")){if(c==='"')q=!q;else if(!q&&(c===","||c==="\n")){r.push(v.replace(/\r$/,""));v="";if(c==="\n"){rows.push(r);r=[]}}else v+=c}if(v||r.length){r.push(v);rows.push(r)}let h=rows.shift();return rows.filter(r=>r.length===h.length).map(r=>Object.fromEntries(h.map((k,i)=>[k,r[i]])))}
 let D=Object.fromEntries(Object.entries(data).map(([k,v])=>[k,parse(v)]));
 const sum=a=>a.reduce((s,x)=>s+x,0),avg=a=>sum(a)/a.length,range=a=>[Math.min(...a),Math.max(...a)],num=(r,k)=>r[k]===undefined||r[k]===""?NaN:Number(r[k]),grp=(a,f)=>{let g={};for(const x of a)(g[f(x)]??=[]).push(x);return g},dot=(a,b)=>sum(a.map((v,i)=>v*b[i])),stats=(y,p)=>({n:y.length,MAE:avg(y.map((v,i)=>Math.abs(v-p[i]))),WAPE:100*sum(y.map((v,i)=>Math.abs(v-p[i])))/sum(y.map(Math.abs)),bias:avg(y.map((v,i)=>p[i]-v))});
 function fit(x,y){let k=x[0].length,a=Array.from({length:k},(_,i)=>Array.from({length:k+1},(_,j)=>sum(x.map((r,l)=>r[i]*(j===k?y[l]:r[j])))));for(let i=0;i<k;i++){let m=i;for(let j=i+1;j<k;j++)if(Math.abs(a[j][i])>Math.abs(a[m][i]))m=j;[a[i],a[m]]=[a[m],a[i]];let v=a[i][i];if(Math.abs(v)<1e-10)throw Error("singular");a[i]=a[i].map(x=>x/v);for(let j=0;j<k;j++)if(j!==i){let f=a[j][i];a[j]=a[j].map((v,l)=>v-f*a[i][l])}}return a.map(r=>r[k])}
 const R={counts:Object.fromEntries(Object.entries(D).map(([k,v])=>[k,v.length]))};
 const wb=(t,r)=>t*Math.atan(.151977*Math.sqrt(r+8.313659))+Math.atan(t+r)-Math.atan(r-1.676331)+.00391838*r**1.5*Math.atan(.023101*r)-4.686035;
 const cols=["Tin","Tout","Tamb","HR","q","w_fan","q_w_lost"];
 const rows=Object.entries(D).filter(([k])=>/^tower_Exp/.test(k)).flatMap(([k,vs])=>vs.map(r=>({campaign:k,...Object.fromEntries(cols.map(c=>[c,num(r,c)]))}))).filter(r=>cols.every(c=>Number.isFinite(r[c]))&&r.q>0&&r.Tin>r.Tout&&r.q_w_lost>=0);
 const key=r=>cols.map(c=>r[c]).join("|"); const by=grp(rows,key);const duplicates=Object.values(by).filter(v=>v.length>1);const cross=duplicates.filter(v=>new Set(v.map(r=>r.campaign)).size>1);
 // Keep unique within campaign; for each held-out campaign exclude any identical record in training.
 const unique=Object.values(grp(rows,r=>r.campaign+"|"+key(r))).map(v=>v[0]).map(r=>({...r,Q:1.163*r.q*(r.Tin-r.Tout),wb:wb(r.Tamb,r.HR)}));
 const fs={W1:r=>[1,r.Q],W2:r=>[1,r.Q,r.wb-15,r.Tamb-25],W3:r=>[1,r.Q,r.wb-15,r.Tamb-25,r.Q*(r.wb-15),r.Q*(r.Tamb-25)],origin_weather:r=>[r.Q,r.Q*(r.wb-15),r.Q*(r.Tamb-25)],origin_fan_flow:r=>[r.Q,r.Q*(r.wb-15),r.Q*(r.Tamb-25),r.Q*(r.w_fan-50)/50,r.Q*Math.log(r.q/15)],origin_fan_flow_Tin:r=>[r.Q,r.Q*(r.wb-15),r.Q*(r.Tamb-25),r.Q*(r.w_fan-50)/50,r.Q*Math.log(r.q/15),r.Q*(r.Tin-37)]};
 const tower=[];for(const [g,te] of Object.entries(grp(unique,r=>r.campaign))){const testkeys=new Set(te.map(key));const tr=unique.filter(r=>r.campaign!==g&&!testkeys.has(key(r)));let results={};for(const [m,f] of Object.entries(fs)){let b=fit(tr.map(f),tr.map(r=>r.q_w_lost));let y=te.map(r=>r.q_w_lost),pred=te.map(r=>dot(b,f(r)));results[m]={...stats(y,pred),negative:pred.filter(v=>v<0).length,coefs:b}}let y=te.map(r=>r.q_w_lost);results.latent=stats(y,te.map(r=>3600*r.Q/(2500.9-2.36*(r.Tin+r.Tout)/2)));tower.push({campaign:g,train:tr.length,test:te.length,results})}
 R.tower={raw:rows.length,within_campaign_unique:unique.length,cross_campaign_duplicate_keys:cross.length,complete_unique:new Set(D.tower_Complete.map(r=>cols.map(c=>num(r,c)).join("|"))).size,folds:tower,loss_boundary:"measured water lost L/h, not independently separated evaporation/drift/blowdown; Q conditional from water flow and temperatures; no same-site forward or cross-site claim"};
 // GPU known configuration prospective descriptors vs observed telemetry, group model-name; remove baseline; no global normalization. 
 const gpu=[];for(const [k,v] of Object.entries(D).filter(([k])=>k.startsWith("gpu_"))){const all=v.map(r=>({g:r.model_name,y:num(r,"power_draw_watts_mean"),m:num(r,"mfu_percentage_mean")/100,u:num(r,"gpu_utilization_mean")/100,v:num(r,"memory_utilization_mean")/100,b:num(r,"batch_size"),s:num(r,"sequence_length"),tok:num(r,"tokens_per_second_mean"),wall:num(r,"power_meter_active_power_w_mean")}));const a=all.filter(r=>r.g&&r.g.toLowerCase()!=="baseline"&&r.y>0&&r.b>0&&r.s>0&&[r.m,r.u,r.v,r.tok].every(Number.isFinite));
 const models={mean:r=>[1],config:r=>[1,Math.log2(r.b),Math.log2(r.s)],MFU:r=>[1,r.m],util:r=>[1,r.u],activity:r=>[1,r.m,r.u,r.v]};
 let results={};for(const [m,f] of Object.entries(models)){let pairs=[],failed=[];for(const [g,te] of Object.entries(grp(a,r=>r.g))){let tr=a.filter(r=>r.g!==g);try{let b=fit(tr.map(f),tr.map(r=>r.y));pairs.push(...te.map(r=>({g,y:r.y,p:dot(b,f(r))})))}catch(e){failed.push(g)}}results[m]={...stats(pairs.map(r=>r.y),pairs.map(r=>r.p)),worst_group_WAPE:Math.max(...Object.values(grp(pairs,r=>r.g)).map(v=>stats(v.map(r=>r.y),v.map(r=>r.p)).WAPE)),failed}}
 const wall=all.filter(r=>r.wall>0&&r.y>0);gpu.push({hardware:k.slice(4),active:a.length,excluded:all.length-a.length,groups:Object.keys(grp(a,r=>r.g)),results,wall_meter_pairs:wall.length,wall_board_ratio:wall.length?range(wall.map(r=>r.wall/r.y)):null});
 }
 R.gpu=gpu;
 const A=D.nrel_Air,L=D.nrel_Liquid;const monthly=A.map((a,i)=>{let l=L[i],av=Object.values(a),lv=Object.values(l);if(av[0]!==lv[0])throw Error("month mismatch");let qa=+av[1],ql=+lv[1],da=+av[3]- +av[2],dl=+lv[3]- +lv[2];return {month:av[0],air_heat_kW:qa,liquid_heat_kW:ql,liquid_fraction:ql/(qa+ql),air_deltaT:da,liquid_deltaT:dl,liquid_supply_C:+lv[2],air_supply_C:+av[2],liquid_inferred_flow_m3h:3600*ql/(4180*dl),air_inferred_flow_m3h:3600*qa/(4180*da)}});R.nrel={months:monthly,liquid_fraction_range:range(monthly.map(r=>r.liquid_fraction)),mean_monthly_fraction:avg(monthly.map(r=>r.liquid_fraction)),air_deltaT_range:range(monthly.map(r=>r.air_deltaT)),liquid_deltaT_range:range(monthly.map(r=>r.liquid_deltaT)),qualification:"reported monthly means; ratio of means, not independently measured flow; combined loop heat fraction not chip capture fraction; no matched IT electricity or water"};
 // dry cooler physical filter and date holdout, measured conditional
 const dry=D.sol.filter(r=>["qdc","Tdc_in","Tdc_out","Tamb","wdc"].every(k=>Number.isFinite(num(r,k)))&&num(r,"qdc")>0&&num(r,"wdc")>0&&num(r,"Tdc_in")>num(r,"Tamb")).map(r=>({date:r.date,Q:1.163*num(r,"qdc")*(num(r,"Tdc_in")-num(r,"Tdc_out")),X:1.163*num(r,"qdc")*(num(r,"Tdc_in")-num(r,"Tamb")),fan:num(r,"wdc")/100}));
 const admiss=dry.filter(r=>r.Q>=0&&r.Q<=r.X);let pr=[];for(const r of admiss){let tr=admiss.filter(s=>s.date!==r.date);let a=fit(tr.map(s=>[s.X]),tr.map(s=>s.Q));let b=fit(tr.map(s=>[s.X,s.X*s.fan]),tr.map(s=>s.Q));pr.push({y:r.Q,const:r.X*Math.max(0,Math.min(1,a[0])),fan:r.X*Math.max(0,Math.min(1,b[0]+b[1]*r.fan))})}
 R.dry={raw:dry.length,admissible:admiss.length,excluded:dry.filter(r=>!admiss.includes(r)),constant:stats(pr.map(r=>r.y),pr.map(r=>r.const)),fan:stats(pr.map(r=>r.y),pr.map(r=>r.fan)),qualification:"strict conditional physical screen, report both screened and prior unscreened results; no independent calorimetry"};
 return R;
}
console.log(JSON.stringify(run(data),null,2));
