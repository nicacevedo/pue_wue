// Node.js, run from repository root. Pinned reference output selections.
import fs from 'node:fs';
const manifest={
  "synthetic": {
    "path": "PUE/SPECpower_full_suite_bundle/Sim_figs/cooling_sim_hourly.csv",
    "blob": "f1dca061d881b80bc5a47a4a6898dec18e5f5800",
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
    ]
  },
  "historical": {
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
    ]
  }
};
const data=Object.fromEntries(Object.entries(manifest).map(([k,v])=>{let a=fs.readFileSync(v.path,'utf8').trimEnd().split(/\r?\n/);return [k,a[0]+'\n'+v.ranges.flatMap(([lo,hi])=>a.slice(lo-1,hi)).join('\n')+'\n']}));
function inspect(datasets){
const result={};
for(const [name,text] of Object.entries(datasets)){const [head,...ls]=text.trim().split(/\r?\n/),cols=head.split(",");const rows=ls.map(l=>Object.fromEntries(l.split(",").map((v,i)=>[cols[i],v])));const all=rows.map(r=>{let n=k=>+r[k],q=n("Q_wet"),qc=n("Qc_wet"),f=n("f_hx"),tw=n("T_cw"),dt=n("dT_chw"),v=n("V_cw"),Ch=q/dt,Cc=v*4180/3600,hx=q-qc,hot=12+dt,limit=Math.max(0,Math.min(q,Ch*(hot-tw-1.5),Cc*(hot-tw-1.5)));let dry=n("Q_dry"),dryc=n("Qc_dry");return {day:r.day,hour:n("hour"),wet:q,dry,wet_chiller:qc,dry_chiller:dryc,wet_HX:hx,dry_HX:dry-dryc,tower_out_C:tw,hot_water_C:hot,condenser_heat_capacity_kW_K:Cc,hot_branch_heat_capacity_kW_K:Ch,optimistic_HX_limit_kW:limit,HX_excess_kW:Math.max(0,hx-limit),HX_cold_side_out_C:Cc>0?tw+hx/Cc:null,wet_chiller_temp_limit_violation:qc>1e-6&&tw>32.000001,water_freeze: q>1e-6&&tw<0,wet_chiller_at_inlet_outside_legacy_CHWS:qc>1e-6,dry_chiller_at_inlet_outside_legacy_CHWS:dryc>1e-6,convergence_K:n("conv_T"),flow_relative_residual:n("conv_V_cw"),feasible:r.ok==="True",Pfac:n("P_fac")}});let active=all.filter(r=>r.wet_HX>1e-6),group={};for(let r of all)(group[r.day]??=[]).push(r);const summary=a=>({n:a.length,wet_HX:a.filter(r=>r.wet_HX>1e-6).length,dry_HX:a.filter(r=>r.dry_HX>1e-6).length,wet_chiller:a.filter(r=>r.wet_chiller>1e-6).length,dry_chiller:a.filter(r=>r.dry_chiller>1e-6).length,wet_HX_pinch_exceed:a.filter(r=>r.HX_excess_kW>1e-6).length,max_HX_excess_kW:Math.max(...a.map(r=>r.HX_excess_kW)),freeze:a.filter(r=>r.water_freeze).length,max_T_residual_K:Math.max(...a.map(r=>r.convergence_K)),stored_infeasible:a.filter(r=>!r.feasible).length});result[name]={summary:summary(all),by_day:Object.fromEntries(Object.entries(group).map(([k,v])=>[k,summary(v)])),rows:all}}
return result;
}
console.log(JSON.stringify(inspect(data),null,2));
