// Node.js; run from repository root. Independent scalar JS port, not native Python.
import fs from 'node:fs';
const manifest={
  "baseline": "f12ace7625a57b9c8b554cf4664015b5423b2d3e",
  "totals": {
    "path": "PUE/SPECpower_full_suite_bundle/Sim_figs/cooling_sim_totals.csv",
    "blob": "d50802f10e1b76f6ed55331a9690b917d0757c86"
  },
  "hourly": {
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
  "physics": "canonical cooling_sim.py c2dfb04b5bc52be1da418ed8eb09b2fea862093d; cooling_gates/native_tower.py and chiller_gate4/benchmark.py"
};
const a=fs.readFileSync(manifest.hourly.path,'utf8').trimEnd().split(/\r?\n/);const h=a[0]+'\n'+manifest.hourly.ranges.flatMap(([lo,hi])=>a.slice(lo-1,hi)).join('\n');
// STRESS ONLY: synthetic +/-4% nontraining IT power, +/-20% electricity rate; zero mean per hour; not observed telemetry.
function run(totals,hourly){
const parse=s=>{let [h,...a]=s.trim().split(/\r?\n/),k=h.split(",");return a.map(l=>Object.fromEntries(l.split(",").map((v,i)=>[k[i],v])))},sum=a=>a.reduce((s,x)=>s+x,0),clip=(v,l,h)=>Math.max(l,Math.min(v,h)),max=a=>Math.max(...a),min=a=>Math.min(...a);
const bis=(f,l,h,n=50)=>{for(let i=0;i<n;i++){let m=(l+h)/2;if(f(m)<0)l=m;else h=m}return(l+h)/2};
const sat=t=>{let p=.61078*Math.exp(17.27*t/(t+237.3)),w=.62198*p/Math.max(101.325-p,1e-4);return [1.006*t+w*(2501+1.86*t),w]};
const psy=(db,wb)=>{let w=clip(((2501-2.326*wb)*sat(wb)[1]-1.006*(db-wb))/(2501+1.86*db-4.186*wb),1e-5,.05);return [w,1.006*db+w*(2501+1.86*db)]};
const capfun=(out,rng,mw,ma,c,hi)=>{let ti=out+rng,cs=(sat(ti)[0]-sat(out)[0])/rng,ms=ma*cs/(mw*4.184),ntu=c*(mw/ma)**.4,x=Math.exp(-ntu*(1-ms)),eps=Math.abs(1-ms)>1e-6?(1-x)/(1-ms*x):ntu/(1+ntu);return [eps*ma*(sat(ti)[0]-hi),ntu]};
const solve=(q,mw,ma,c,wb,hi)=>bis(t=>capfun(t,q/(mw*4.184),mw,ma,c,hi)[0]-q,wb-10,70);
const mwd=1600/(4.184*5),gd=mwd/1.25,c=bis(c=>28-solve(1600,mwd,gd,c,24,psy(35,24)[1]),.05,20);
const cache=new Map();
function cell(i,j,k,mode){const key=[i,j,k,mode].join(",");if(cache.has(key))return cache.get(key);let l=.05+.95*i/11,db=-4+2*j,wb=Math.min(-6+k,db-.1),q=1600*l,mw=mwd*Math.max(.3,l),[wi,hi]=psy(db,wb),target=Math.max(wb+4,mode?10.5:18),ma=gd;if(solve(q,mw,gd,c,wb,hi)<target){let lo=.15*gd;ma=solve(q,mw,lo,c,wb,hi)<=target?lo:bis(m=>target-solve(q,mw,m,c,wb,hi),lo,gd,40)}let out=solve(q,mw,ma,c,wb,hi),ntu=capfun(out,q/(mw*4.184),mw,ma,c,hi)[1],ho=hi+q/ma,hse=hi+(ho-hi)/(1-Math.exp(-ntu)),ws=h=>sat(bis(t=>sat(t)[0]-h,-30,100,45))[1],wse=ws(hse),wo=Math.min(wse+(wi-wse)*Math.exp(-ntu),ws(ho)),v=[ma*Math.max(wo-wi,0)*3600/q,ma/gd,out];cache.set(key,v);return v}
const B=1431.4741688421907,CAP=2*B,R=4180,A=.4/(1.2*1.006*12*.65),CREJ=B*(1+1/6.1)/(1-150/(.7*R*5)),VCH=CAP/(R*6),VCW=CREJ/(R*5);
function tower(q,db,wb,mode){let x=[clip((clip(q/CREJ,.05,1)-.05)/.95*11,0,10.999),clip((db+4)/2,0,24.999),clip(Math.min(wb,db)+6,0,37.999)],i=x.map(Math.floor),w=x.map((v,k)=>v-i[k]),a=[0,0,0];for(let u=0;u<2;u++)for(let v=0;v<2;v++)for(let z=0;z<2;z++){let p=(u?w[0]:1-w[0])*(v?w[1]:1-w[1])*(z?w[2]:1-w[2]),r=cell(i[0]+u,i[1]+v,i[2]+z,mode);for(let k=0;k<3;k++)a[k]+=p*r[k]}return [q*a[0],a[1],a[2]]}
function loop(q,dt,dp,vd){let v=q/(R*dt);for(let j=0;j<4;j++)v=Math.max(.3*vd,(q+v*dp/.7)/(R*dt));return [v,v*dp/.7]}
const wet={cap:[.4007341,.001148568,.0001049504,.05574667,-.001646131,.0013232],eir:[.6287646,-.03024605,.0006137016,.01805826,.0001640653,-.0001113802],plr:[.09299787,.3244475,.5818753],cop:6.1,lo:.1,y:[12.78,35],ref:29.44},dry={cap:[1.0433825,.0407073,.0004506,-.0041514,-.0000886,-.0003467],eir:[.5961915,-.0099496,.0007888,.0004506,.0004875,-.0007623],plr:[.141,.655,.203],cop:2.9,lo:.25,y:[12.7,51.67],ref:35};
const maps={w:{t:[18,20,25,28,30,32,35],q:[510,501,478,463.5,453,443,427.5],p:[55.2,56,59,61.6,63.7,66,70.05]},d:{t:[5,10,15,20,25,30,35,40,48],q:[435.2,442,445.4,442,425,408,387.6,367.2,343.4],p:[85.05,86.1,84,91.35,97.65,103.95,111.3,115.5,122.85]}};
const interp=(t,x,y)=>{if(t<=x[0])return y[0];if(t>=x.at(-1))return y.at(-1);let i=x.findIndex(v=>v>=t);return y[i-1]+(y[i]-y[i-1])*(t-x[i-1])/(x[i]-x[i-1])};
const biq=(a,x,y)=>a[0]+a[1]*x+a[2]*x*x+a[3]*y+a[4]*y*y+a[5]*x*y,quad=(a,r)=>a[0]+a[1]*r+a[2]*r*r;
function ch(Q,t,k,kind,candidate){let T=clip(t,...k.y),cap=B/4*biq(k.cap,12,T)/biq(k.cap,12,k.ref),p=cap/k.cop*biq(k.eir,12,T)/(biq(k.eir,6.67,k.ref)*quad(k.plr,1));if(candidate){let m=maps[kind];cap=interp(t,m.t,m.q);p=interp(t,m.t,m.p)/quad(k.plr,1)}if(Q<1e-9*cap)return {P:0,cap:4*cap};let need=clip(Math.ceil(Q/cap-1e-9),1,4),best=Infinity;for(let n=need;n<=4;n++){let r=Q/(n*cap);best=Math.min(best,n*p*quad(k.plr,Math.max(r,k.lo))*Math.min(r/k.lo,1))}return {P:best,cap:4*cap}}
const price=[.1,.1,.1,.1,.1,.1,.12,.16,.16,.1,.05,.05,.05,.05,.05,.08,.14,.24,.24,.24,.24,.18,.12,.12];
const profiles={"hot-dry":[33,8,19,2],"hot-humid":[31,4,25,1.5],"mild":[13,5,8,2],"shoulder":[18,4,12,1.5],"cold":[3,4,0,2]};
const cyc=(m,a,t)=>m+a*Math.cos(2*Math.PI*(t-15)/24);
const delta=1.07*1.5*(1024*(.3138*(.6023+1.0553*0+.3062*.1+.6286*.9-.2247*.81)-.0484)+512*(.151*(.4552+.569*.1+.2192*.9+.2964*.81)-.042));
function action(it,db,wb,pr,share,hx_on,candidate){let qe=it*1.02*1.03,pair=A*qe,[vchw,wchw]=loop(qe+pair,6,200,VCH),q=qe+pair+wchw,dt=q/(R*vchw),qw=share*q,qd=(1-share)*q,hx=t=>clip((12+dt-t-1.5)/dt,0,1),econ=hx_on&&(wb+1.5<12+dt),fw=hx_on?hx(wb+4):0,fd=clip((12+dt-db-5)/dt,0,1),qcw=qw*(1-fw),qcd=qd*(1-fd),twc=Math.max(wb+4,18),pw=ch(qcw,twc,wet,"w",candidate),pd=ch(qcd,db,dry,"d",candidate),v=0,r=0,pp=0;
function refresh(){if(qw+pw.P>0){let a=loop(qw+pw.P,5,150,VCW);v=a[0];r=qw+pw.P+a[1];pp=a[1]/.93}else{v=r=pp=0}}
refresh();for(let j=0;j<4;j++){let tw=tower(Math.max(r,1e-9),db,wb,econ?1:0)[2];econ=econ&&hx(tw)>0;fw=econ?hx(tw):0;qcw=qw*(1-fw);twc=Math.max(tw,18);pw=ch(qcw,twc,wet,"w",candidate);refresh()}
let [E,f,tw]=tower(Math.max(r,1e-9),db,wb,econ?1:0);if(!r)E=0;let pfan=r>0?.01*CREJ*f**3:0,pdry=.02*qd*fd,pc=pw.P+pd.P+pp+pfan+pdry+pair+wchw/.93,pf=(qe+pc+30)*1.015,water=E/1000,cost=pr*pf+13.5*water;let ok=qw<=B+1e-7&&qd<=B+1e-7&&r<=CREJ+1e-7&&qcw<=pw.cap+1e-7&&qcd<=pd.cap+1e-7&&!(qcw>1e-6&&tw>32+1e-6)&&pf<=2550+1e-7;if(candidate)ok=ok&&!(qcw>1e-6&&(twc<18||twc>35))&&!(qcd>1e-6&&(db<5||db>48));return {ok,cost,pf,water,freeW:qw*fw,freeD:qd*fd,share,hx_on,wetCh:qcw,dryCh:qcd,tw,db,wb,flags:{power:pf>2550+1e-7,wet_transport:qw>B+1e-7,dry_transport:qd>B+1e-7,tower_rej:r>CREJ+1e-7,wet_mechanical:qcw>pw.cap+1e-7,dry_mechanical:qcd>pd.cap+1e-7,wet_high_temp:qcw>1e-6&&tw>32+1e-6,wet_domain:candidate&&qcw>1e-6&&(twc<18||twc>35),dry_domain:candidate&&qcd>1e-6&&(db<5||db>48)}}}
let rows=parse(hourly),tot=parse(totals);const days=Object.keys(profiles),out={calibration:c,deltaTraining_kW:delta,reference_checks:[],complexity:{},time:[],flexibility:[],fine_evaluation:[]};
for(const c of ["C1","C2","C3"]){let a=tot.filter(r=>r.combo.endsWith(c)),feas=a.filter(r=>r.feasible==="True"),fixed=a.filter(r=>r.feasible_fixed==="True");out.complexity[c]={n:a.length,feasible:feas.length,fixed_feasible:fixed.length,max_regret_pct:max(feas.map(r=>+r.regret_pct)),max_fixed_regret_pct:max(fixed.map(r=>+r.regret_fixed_pct))}}
const choices=Array.from({length:22},(_,i)=>[Math.floor(i/2)/10,i%2===1]);
function best(a){let i=-1;for(let j=0;j<a.length;j++)if(a[j].ok&&(i===-1||a[j].cost<a[i].cost-1e-9))i=j;return i}
function grid(day,a,n,fine){let [m,am,b,ab]=profiles[day];return Array.from({length:24*n},(_,i)=>{let h=Math.floor(i/n),t=fine?i/n:h,r=a[h],base=+r.P_IT-(+r.train)*delta;let db=cyc(m,am,t),wb=cyc(b,ab,t);return [0,1].map(g=>choices.map(([s,z])=>action(base*(1+(fine ? .04*Math.sin(2*Math.PI*(i%n)/n) : 0))+g*delta,db,wb,price[h]*(1+(fine ? .20*Math.cos(2*Math.PI*(i%n)/n) : 0)),s,z,true)))})}
function block(G,steps,ctrl){let b=[];for(let i=0;i<G.length;i+=steps){let a=[];for(let g=0;g<2;g++){let list=[],valid=true;for(let j=i;j<i+steps;j+=ctrl){let ag=choices.map((_,k)=>{let seq=G.slice(j,j+ctrl).map(v=>v[g][k]);return {ok:seq.every(v=>v.ok),cost:sum(seq.map(v=>v.cost)),seq,k}}),k=best(ag);if(k<0){valid=false;break}list.push(...ag[k].seq)}a.push({ok:valid,cost:valid?sum(list.map(r=>r.cost))/12:Infinity,seq:list})}b.push(a)}return b}
function select(B,N,base=null,budget=Infinity){let forceOn=[],forceOff=[],opt=[];B.forEach((a,i)=>{if(!a[0].ok&&!a[1].ok)forceOff.push(-1);else if(!a[0].ok)forceOn.push(i);else if(!a[1].ok)forceOff.push(i);else opt.push(i)});if(forceOff.includes(-1)||forceOn.length>N||forceOn.length+opt.length<N)return null;
let g=Array(B.length).fill(0);if(base===null){forceOn.forEach(i=>g[i]=1);opt.sort((i,j)=>(B[i][1].cost-B[i][0].cost)-(B[j][1].cost-B[j][0].cost)||i-j).slice(0,N-forceOn.length).forEach(i=>g[i]=1)}else{let dp=new Map([["0,0",{v:0,g:[]}]]);for(let t=0;t<B.length;t++){let nx=new Map;for(let [key,z] of dp){let [a,b]=key.split(",").map(Number);for(let k=0;k<2;k++)if(B[t][k].ok&&a+k<=N&&b+(k&&!base[t]?1:0)<=budget){let nk=[a+k,b+(k&&!base[t]?1:0)].join(","),v=z.v+B[t][k].cost;if(!nx.has(nk)||v<nx.get(nk).v)nx.set(nk,{v,g:[...z.g,k]})}}dp=nx}let z=[...dp.entries()].filter(([k])=>+k.split(",")[0]===N).map(x=>x[1]).sort((a,b)=>a.v-b.v)[0];if(!z)return null;g=z.g}
let seq=B.flatMap((a,i)=>a[g[i]].seq),trans=0,coolChanges=0;for(let i=1;i<g.length;i++)trans+=g[i]!==g[i-1];for(let i=1;i<seq.length;i++)coolChanges+=(seq[i].share!==seq[i-1].share||seq[i].hx_on!==seq[i-1].hx_on);return {g,objective:sum(B.map((a,i)=>a[g[i]].cost)),energy_MWh:sum(seq.map(r=>r.pf))/12000,water_m3:sum(seq.map(r=>r.water))/12,peak_kW:max(seq.map(r=>r.pf)),training_transitions:trans,cooling_command_transitions:coolChanges,training_h:20}}
for(let day of days){let a=rows.filter(r=>r.day===day);if(a.length!==24)throw Error("missing day");let [m,am,b,ab]=profiles[day];let errors=a.map((r,i)=>{let v=action(+r.P_IT,cyc(m,am,i),cyc(b,ab,i),price[i],+r.tower_share,+r.app_req>0,false);return {cost:v.cost- +r.cost,power:v.pf- +r.P_fac,water:v.water- +r.V_cons}});out.reference_checks.push({day,n:24,max_cost_abs:max(errors.map(x=>Math.abs(x.cost))),max_power_abs:max(errors.map(x=>Math.abs(x.power))),max_water_abs:max(errors.map(x=>Math.abs(x.water))),daily_cost_diff:sum(errors.map(x=>x.cost))});
let G=grid(day,a,12,true),flat=grid(day,a,1,false),flatFine=flat.flatMap(r=>Array(12).fill(r));
for(let [label,GG] of [["smooth_weather",G],["flat_weather",flatFine]])for(let n of [12,6,3,1])for(let ctrl of [...new Set([n,1])]){let B=block(GG,n,ctrl),z=select(B,20*12/n);out.time.push({day,input:label,workload_min:n*5,cooling_min:ctrl*5,feasible:!!z,...z})}
let B=block(G,12,1),mandatory=B.map((a,i)=>!a[0].ok?i:-1).filter(i=>i>=0),avail=B.map((a,i)=>a[1].ok?i:-1).filter(i=>i>=0),base=Array(24).fill(0);mandatory.forEach(i=>base[i]=1);avail.filter(i=>!base[i]).slice(0,20-mandatory.length).forEach(i=>base[i]=1);if(sum(base)===20&&B.every((a,i)=>a[base[i]].ok)){for(let f of [0,1,2,4]){let z=select(B,20,base,f);out.flexibility.push({day,movable_h:f,feasible:!!z,reference_g:base,...z})}}else out.flexibility.push({day,feasible:false,reason:"chronological baseline infeasible"});
// Optimize coarse sampled weather with hourly fixed cooling, then apply SAME exact commands to finer weather.
let F=block(flatFine,12,12),s=select(F,20);if(s){let fine=[],bad=0;for(let h=0;h<24;h++){let v=F[h][s.g[h]].seq[0],k=choices.findIndex(([x,y])=>x===v.share&&y===v.hx_on);for(let j=0;j<12;j++){let z=G[h*12+j][s.g[h]][k];fine.push(z);bad+=!z.ok}}out.fine_evaluation.push({day,coarse_cost:s.objective,actual_fine_cost:sum(fine.map(r=>r.cost))/12,infeasible_slots:bad,flags:Object.fromEntries(Object.keys(fine[0].flags).map(k=>[k,fine.filter(r=>r.flags[k]).length])),peak_kW:max(fine.map(r=>r.pf)),max_power_excess_kW:Math.max(0,max(fine.map(r=>r.pf))-2550)})}}
out.cache_cells=cache.size;return out
}
console.log(JSON.stringify(run(fs.readFileSync(manifest.totals.path,'utf8'),h),null,2));
