// Node.js: run from repository root; selects only the pinned reference rows.
import fs from 'node:fs';
const inputs={
  "test": {
    "path": "PUE/SPECpower_full_suite_bundle/Sim_figs/test/cooling_sim_hourly.csv",
    "blob": "9cd068615d230b4c2ebac83ecea3c872b4b8d13d",
    "ranges": [
      [
        626,
        649
      ],
      [
        1562,
        1585
      ],
      [
        2498,
        2521
      ],
      [
        3434,
        3457
      ],
      [
        4370,
        4393
      ]
    ],
    "totals_blob": "417ce2fcea336c3d0a2ddad6cfa2b889cd91b1b0"
  },
  "test/tower_only": {
    "path": "PUE/SPECpower_full_suite_bundle/Sim_figs/test/tower_only/cooling_sim_hourly.csv",
    "blob": "5d88961a5c7ccf345ca8fe5fc61a45aad12ceaab",
    "ranges": [
      [
        626,
        649
      ],
      [
        1562,
        1585
      ],
      [
        2498,
        2521
      ],
      [
        3434,
        3457
      ],
      [
        4370,
        4393
      ]
    ],
    "totals_blob": "f55a481f0ffd636d7ea2b81ba41102aa1c1cd9c9"
  }
};
const tables=Object.fromEntries(Object.entries(inputs).map(([k,v])=>{let a=fs.readFileSync(v.path,'utf8').trimEnd().split(/\r?\n/);return [k,a[0]+'\n'+v.ranges.flatMap(([lo,hi])=>a.slice(lo-1,hi)).join('\n')+'\n']}));
function audit(tables){
 const parse=t=>{let [h,...rows]=t.trim().split(/\r?\n/);h=h.split(",");return rows.map(l=>Object.fromEntries(l.split(",").map((v,i)=>[h[i],v])))};
 const S={};
 for(const [k,v] of Object.entries(tables)){
 let a=parse(v),num=(r,f)=>Number(r[f]),sum=(r,fs)=>fs.reduce((s,f)=>s+num(r,f),0);
 const fs={
 electrical:r=>num(r,"P_fac")-sum(r,["P_IT","P_cool","P_other"]),
 IT:r=>num(r,"P_IT")-sum(r,["P_CPU","P_GPU","P_NET"]),
 plant:r=>num(r,"Q_plant")-sum(r,["Q_elec","P_hall_fan","W_chw_pump"]),
 wet_rejection:r=>num(r,"Q_rej")-sum(r,["Q_wet","P_ch_wet"])-.93*num(r,"P_cw_pump"),
 wet_dry:r=>num(r,"Q_plant")-sum(r,["Q_wet","Q_dry"]),
 cooling_power:r=>num(r,"P_cool")-sum(r,["P_ch_wet","P_ch_dry","P_cw_pump","P_tower_fan","P_dry_fan","P_hall_fan"])-num(r,"W_chw_pump")/.93,
 CHW_flow:r=>num(r,"Q_plant")-4180*num(r,"V_chw")/3600*num(r,"dT_chw"),
 CW_flow:r=>num(r,"Q_rej")-4180*num(r,"V_cw")/3600*num(r,"dT_cw"),
 water:r=>num(r,"V_wd")-sum(r,["V_cons","V_dis"]),
 water_cycles:r=>num(r,"V_wd")-4/3*num(r,"V_cons")
 };
 let daily={};for(const r of a)(daily[r.day]??=[]).push(r);
 S[k]={n:a.length,max_absolute_residual:Object.fromEntries(Object.entries(fs).map(([f,fn])=>[f,Math.max(...a.map(r=>Math.abs(fn(r))))])),max_convergence_T_K:Math.max(...a.map(r=>num(r,"conv_T"))),over_power:a.filter(r=>num(r,"P_fac")>2550+1e-6).length,reported_infeasible:a.filter(r=>r.ok!=="True").length,daily:Object.entries(daily).map(([day,rs])=>{let E=rs.reduce((s,r)=>s+num(r,"P_fac"),0),it=rs.reduce((s,r)=>s+num(r,"P_IT"),0),water=rs.reduce((s,r)=>s+num(r,"V_cons"),0);return {day,hours:rs.length,training_hours:rs.reduce((s,r)=>s+num(r,"train"),0),PUE:E/it,WUE_L_per_IT_kWh:1000*water/it}})};
 }
 return S
}
console.log(JSON.stringify(audit(tables),null,2));
