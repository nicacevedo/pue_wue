// Run with Node.js from repository root. External sources must be placed under external_inputs/<key>.txt; line-range excerpts exactly as pinned in manifest.
import fs from 'node:fs';
const manifest={
  "VeroLine50slash150dash4slash2": {
    "repo": "lbl-srg/modelica-buildings",
    "path": "Buildings/Fluid/Movers/Data/Pumps/Wilo/VeroLine50slash150dash4slash2.mo",
    "ref": "v13.0.0",
    "blob": "6e334237b051d681894e28ed9e117b4160c306a0"
  },
  "VeroLine80slash115dash2comma2slash2": {
    "repo": "lbl-srg/modelica-buildings",
    "path": "Buildings/Fluid/Movers/Data/Pumps/Wilo/VeroLine80slash115dash2comma2slash2.mo",
    "ref": "v13.0.0",
    "blob": "135a2a4f5673b7cb8b8b5b8d68ca04a5bc9653f3"
  },
  "fan": {
    "repo": "lbl-srg/modelica-buildings",
    "path": "Buildings/Fluid/Movers/Data/Fans/Greenheck/BIDW18.mo",
    "ref": "v13.0.0",
    "blob": "d0ee27b769334ef04a4154818f61824235b54147"
  },
  "CronolineIL80slash220dash4slash4": {
    "repo": "lbl-srg/modelica-buildings",
    "path": "Buildings/Fluid/Movers/Data/Pumps/Wilo/CronolineIL80slash220dash4slash4.mo",
    "ref": "v13.0.0",
    "blob": "d7426568755d0c0b7d5562d7beefe21a482c24f2"
  },
  "Stratos80slash1to12": {
    "repo": "lbl-srg/modelica-buildings",
    "path": "Buildings/Fluid/Movers/Data/Pumps/Wilo/Stratos80slash1to12.mo",
    "ref": "v13.0.0",
    "blob": "1e24c346c880cf37d7c5646b17ea190a87074f6e"
  },
  "nrel_201609": {
    "repo": "M-D-Murphy/Data-Centre-Waste-Heat",
    "path": "NREL_HPCDC_201609.csv",
    "ref": "main",
    "blob": "14a1e5e0b978ad4033ac3d7aea2522ad898cca5d",
    "start_line": 2,
    "end_line": 1441
  },
  "domain": {
    "repo": "nicacevedo/pue_wue",
    "path": "PUE/SPECpower_full_suite_bundle/my_docs_md/ResearchRegistry/2026-12-10/LB03_equipment_joint_repair/domain_demand.csv",
    "ref": "c26f569dd6874eca4c36118a3022f2d0a5ff27ac",
    "blob": "2fc65b7f043fd825d6db2947dccc185675cab224"
  },
  "nrel_201703": {
    "repo": "M-D-Murphy/Data-Centre-Waste-Heat",
    "path": "NREL_HPCDC_201703.csv",
    "ref": "main",
    "blob": "db350d5db33c32a9ec922fb160147d7d9eab3833",
    "start_line": 2,
    "end_line": 1441
  },
  "nrel_201612": {
    "repo": "M-D-Murphy/Data-Centre-Waste-Heat",
    "path": "NREL_HPCDC_201612.csv",
    "ref": "main",
    "blob": "a535fcff2dffc7dc9e21958c077be9db1520017b",
    "start_line": 2,
    "end_line": 1441
  },
  "nrel_201706": {
    "repo": "M-D-Murphy/Data-Centre-Waste-Heat",
    "path": "NREL_HPCDC_201706.csv",
    "ref": "main",
    "blob": "f6f1d51a7302561680750b1ed57f47a61150ed45",
    "start_line": 2,
    "end_line": 1441
  },
  "weather": {
    "repo": "nicacevedo/pue_wue",
    "path": "PUE/SPECpower_full_suite_bundle/Real Traces for Simulation/historical_inputs_2024.csv",
    "ref": "c26f569dd6874eca4c36118a3022f2d0a5ff27ac",
    "blob": "a67cce7e037c10de14f7a1d84186939983ce2e63"
  }
};
const inputs=Object.fromEntries(Object.entries(manifest).map(([k,v])=>[k,fs.readFileSync(v.repo==="nicacevedo/pue_wue"?v.path:"independent_reference_audit/cooling_gates/external_inputs/"+k+".txt",'utf8')]));
function analyze(inputs){
const sum=a=>a.reduce((s,x)=>s+x,0),mean=a=>sum(a)/a.length,range=a=>[Math.min(...a),Math.max(...a)],quant=(a,p)=>{let s=a.slice().sort((a,b)=>a-b),i=(s.length-1)*p,j=Math.floor(i);return s[j]+(s[Math.min(j+1,s.length-1)]-s[j])*(i-j)},wape=(y,p)=>100*sum(y.map((v,i)=>Math.abs(v-p[i])))/sum(y.map(Math.abs)),csv=t=>{let [h,...ls]=t.trim().split(/\r?\n/);h=h.split(",");return ls.map(l=>Object.fromEntries(l.split(",").map((v,i)=>[h[i],v])))},inter=(x,a,b)=>{let i=a.findIndex(v=>v>=x);if(i<=0)return b[0];return b[i-1]+(b[i]-b[i-1])*(x-a[i-1])/(a[i]-a[i-1])};
function mover(s){let arr=k=>s.match(new RegExp("\\b"+k+"\\s*=\\s*\\{([^}]+)\\}"))?.[1].split(",").map(Number);let f=arr("V_flow"),p=arr("P"),h=arr("dp");if(!f||!p||!h||f.length!==p.length||f.length!==h.length)throw Error("bad mover");let e=f.map((v,i)=>v*h[i]/p[i]),idx=e.indexOf(Math.max(...e)),fixed=f.map((v,i)=>v*h[i]/(.7*.93)),design=f.map((v,i)=>v*h[i]/e[idx]),a=[],b=[],c=[];for(let i=1;i<f.length-1;i++){let ff=f.filter((_,j)=>j!==i),pp=p.filter((_,j)=>j!==i),hh=h.filter((_,j)=>j!==i);a.push(p[i]);b.push(inter(f[i],ff,pp));c.push(h[i]);}return {n:f.length,flow_m3s:range(f),pressure_Pa:range(h),power_W:range(p),efficiency:range(e),best_efficiency:e[idx],fixed_eff_WAPE:wape(p,fixed),best_eff_WAPE:wape(p,design),interior_LOO_power_WAPE:wape(a,b),zero_flow_power_W:f[0]===0?p[0]:null,points:f.map((v,i)=>({flow:v,dp:h[i],power:p[i],eff:e[i]}))}}
const pumps={};for(let k of Object.keys(inputs).filter(k=>/^(Cronoline|VeroLine|Stratos)/.test(k)))pumps[k]=mover(inputs[k]);const fan=mover(inputs.fan); // source flag hydraulic true: input is shaft power, not electric
const nrel={};for(let [k,s] of Object.entries(inputs).filter(([k])=>k.startsWith("nrel_"))){let rows=s.trim().split(/\r?\n/).map(l=>{let [t,...r]=l.split(",");return {t,v:r.map(Number)}});let v=rows.filter(r=>r.v.length===6&&r.v.every(Number.isFinite)&&r.v[0]>0&&r.v[3]>0&&r.v[2]>r.v[1]&&r.v[5]>r.v[4]);let a=v.map(({v:r})=>r[3]/(r[0]+r[3])),air=v.map(({v:r})=>r[0]*3600/(4180*(r[2]-r[1]))),liq=v.map(({v:r})=>r[3]*3600/(4180*(r[5]-r[4])));const times=rows.map(r=>Date.parse(r.t.replace(" "," ")));let gaps=0,dup=0,missing=0;for(let i=1;i<times.length;i++){let d=(times[i]-times[i-1])/60000;if(d===0)dup++;if(d>1){gaps++;missing+=d-1}}nrel[k]={raw:rows.length,valid:v.length,first:rows[0].t,last:rows.at(-1).t,nonunit_gaps:gaps,duplicate_adjacent_timestamps:dup,missing_minutes_between_rows:missing,liquid_fraction:[quant(a,.05),quant(a,.5),quant(a,.95)],ratio_of_sums:sum(v.map(r=>r.v[3]))/sum(v.map(r=>r.v[0]+r.v[3])),air_deltaT:range(v.map(r=>r.v[2]-r.v[1])),liquid_deltaT:range(v.map(r=>r.v[5]-r.v[4])),air_inferred_flow_5_50_95:[.05,.5,.95].map(p=>quant(air,p)),liquid_inferred_flow_5_50_95:[.05,.5,.95].map(p=>quant(liq,p))}}
const D=csv(inputs.domain).filter(r=>r.active==="True"&&+r.available_capacity_per_unit_legacy_kW>0);const faults={};for(let b of ["w","d"]){let a=D.filter(r=>r.branch===b),n=a.filter(r=>+r.load_kW>3*+r.available_capacity_per_unit_legacy_kW+1e-6);faults[b]={active:a.length,fail_unchanged_branch_allocation_one_unit_out:n.length,max_deficit_kW:Math.max(0,...n.map(r=>+r.load_kW-3*+r.available_capacity_per_unit_legacy_kW)),max_load_fraction_of_4_units:Math.max(...a.map(r=>+r.load_kW/(4*+r.available_capacity_per_unit_legacy_kW))),examples:n.slice(0,6).map(r=>({case:r.case,model:r.model,hour:r.hour,load:+r.load_kW,capacity_3:3*+r.available_capacity_per_unit_legacy_kW}))}}
const pSat=t=>.61078*Math.exp(17.27*t/(t+237.3)),dew=w=>{let p=101.325*w/(.62198+w),l=Math.log(p/.61078);return 237.3*l/(17.27-l)},weather=csv(inputs.weather).map(r=>{let db=+r.T_db_C,wb=+r.T_wb_C,ws=.62198*pSat(wb)/(101.325-pSat(wb)),w=Math.max(1e-6,((2501-2.326*wb)*ws-1.006*(db-wb))/(2501+1.86*db-4.186*wb));return {db,wb,dew:dew(w),inlet:db+1.5,RH:100*(101.325*w/(.62198+w))/pSat(db+1.5)}});const airside={n:weather.length,A1_A4_screen:weather.filter(r=>r.inlet>=18&&r.inlet<=27&&r.dew>=-9&&r.dew<=15&&r.RH<=70).length,H1_screen:weather.filter(r=>r.inlet>=18&&r.inlet<=22&&r.dew>=-9&&r.dew<=13&&r.RH<=70).length,dew_range:range(weather.map(r=>r.dew)),qualification:"Illustrative direct outdoor air plus 1.5K rise, no mixing/humidification, standard pressure; 70% RH case only, site corrosion/ITE-specific limits not included; necessary screen, not feasibility."};
const water=[];for(let c of [2,3,4,5,6,8])for(let drift of [0,0.001,0.005,0.02]){let E=1.5,flow=200,D=drift*flow,B=E/(c-1)-D,M=E+B+D;water.push({cycles:c,drift_fraction:drift,evap_m3h:E,drift_m3h:D,blowdown_m3h:B,makeup_m3h:M,feasible:B>=0,consumption_if_drift_lost:E+D,water_residual:M-E-B-D,solute_residual:M-c*(B+D)})}
const cdu={vertiv:{nominal_kW:1368,ATD_K:4,nominal_flow_Ls:20,OEM_external_kPa:244,Modelica_external_kPa:500,head_difference_pct:100*(500/244-1),OEM_external_hydraulic_kW:20*244/1000,modelica_external_hydraulic_kW:20*500/1000,primary_dp_kPa:84,primary_hydraulic_kW:20*84/1000,pump2_max_electric_kW:13.7,pump3_max_electric_kW:20.5,nominal_flow_2pumps:1200,max_flow_3pumps:1800,primary_dp_basis:"OEM 20% glycol at 27 C; Modelica plant-side water, not directly equivalent"},google:{nominal_kW:2000,ATD_K:3,table_facility_in_C:26.8,record_implied_facility_in_C:45-3,table_IT_dp_kPa:[551.581,620.528],record_dp_kPa:827,table_facility_dp_kPa:[103.421,186.159],record_facility_dp_kPa:80,reported_electric_kW:74,reported_power_ratio:74/2000},qualification:"Source cross-check, not measured performance; inconsistent operating points are not necessarily errors but must be reconciled before reuse."};
const rack=[];for(let ts of [18,20,22,24])for(let r of [0,.1,.2,.3,.4,.5]){let inlet=ts+r*12/(1-r);rack.push({supply_C:ts,recirculation:r,inlet_C:inlet,A1_A4_recommended_max_pass:inlet<=27,H1_recommended_max_pass:inlet<=22})}
return {pumps,fan,nrel,faults,airside,water,cdu,rack};
}
console.log(JSON.stringify(analyze(inputs),null,2));
