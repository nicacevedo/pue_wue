// Node.js, no dependencies. Execute from repo root. Inputs pinned in manifest.json.
import fs from 'node:fs';
const manifest={
  "Exp1": {
    "path": "AlmeriaCoolingTower/wct_pilot_plant_dataset/data/Exp1.csv",
    "blob": "b119a50e250d426d96b1520e32d07dd2d0aa062a"
  },
  "Exp2": {
    "path": "AlmeriaCoolingTower/wct_pilot_plant_dataset/data/Exp2.csv",
    "blob": "cf7557e2de0ef1b008c8e1156d3625ee108a7ec6"
  },
  "Exp3": {
    "path": "AlmeriaCoolingTower/wct_pilot_plant_dataset/data/Exp3.csv",
    "blob": "ce797fc5680228f2d3e6ee57a8f460f54bbb384c"
  }
};
const input=Object.fromEntries(Object.entries(manifest).map(([k,v])=>[k,fs.readFileSync(v.path,'utf8')]));
function audit(input){
const sum=a=>a.reduce((s,x)=>s+x,0),mean=a=>sum(a)/a.length,range=a=>[Math.min(...a),Math.max(...a)],clip=(x,a,b)=>Math.min(b,Math.max(a,x)),wape=(a,b)=>100*sum(a.map((x,i)=>Math.abs(x-b[i])))/sum(a.map(Math.abs)),rmse=(a,b)=>Math.sqrt(mean(a.map((x,i)=>(x-b[i])**2))),median=a=>{let s=a.slice().sort((a,b)=>a-b),i=Math.floor(s.length/2);return (s[i]+s[s.length-1-i])/2},bisect=(f,a,b,n=50)=>{for(let i=0;i<n;i++){let m=(a+b)/2;if(f(m)<0)a=m;else b=m}return (a+b)/2};
const B=(c,x,y)=>c[0]+c[1]*x+c[2]*x*x+c[3]*y+c[4]*y*y+c[5]*x*y;
const wet={cap:[.4007341,.001148568,.0001049504,.05574667,-.001646131,.0013232],eir:[.6287646,-.03024605,.0006137016,.01805826,.0001640653,-.0001113802],plr:[.09299787,.3244475,.5818753],cop:6.1,ax:6.67,ay:29.44};
const dry={cap:[1.0433825,.0407073,.0004506,-.0041514,-.0000886,-.0003467],eir:[.5961915,-.0099496,.0007888,.0004506,.0004875,-.0007623],plr:[.141,.655,.203],cop:2.9,ax:6.67,ay:35};
const airTables={
"DCF065DX-12FWW0":[[650.9,179.4,668.9,180.9,687.1,182.5,724.1,185.8,761.6,189.3,799.8,192.9],[612.6,198.1,629.6,199.7,646.7,201.3,681.5,204.7,716.9,208.2,753,211.9],[571.3,219.1,587.1,220.8,603,222.4,635.5,225.9,668.7,229.5,702.5,233.3],[527,242.6,541.5,244.3,556.2,246,586.3,249.5,617.1,253.2,648.6,257.1]],
"DCF050DX-13DXY0":[[498.8,121.7,513.6,122.5,528.6,123.3,559,125,590.1,126.8,621.9,128.6],[472.6,133.8,486.6,134.6,500.8,135.4,529.8,137.1,559.5,138.9,589.9,140.8],[444,147.6,457.2,148.4,470.6,149.3,498,151,526.1,152.8,555,154.8],[413.2,163.3,425.5,164.1,438,164.9,463.3,166.7,490.1,168.6,517.3,170.6]],
"DCF055DX-14DPV0":[[539.4,128.2,555.3,129.1,571.4,130,604.2,131.8,637.8,133.8,672,135.8],[510.8,141.2,526,142.1,541.3,142.9,572.6,144.7,604.7,146.7,637.4,148.8],[479.7,156.1,494,157,508.5,157.8,538.1,159.6,568.4,161.6,599.5,163.6],[446.1,173,459.4,173.8,473,174.7,500.7,176.5,529.2,178.5,558.5,180.5]]};
const wetTables={"365":[[341.1,60,333.1,61.6,326.1,64.3],[352.4,61.1,347.3,62.9,337.1,65.2],[364,62,359.6,63.6,345.8,66],[377.5,63.1,368,64.4,356.7,67.1],[388.8,63.7,383.3,65.5,372.7,67.8],[402.9,65,394.9,66.5,384,68.9],[424.8,66.3,414.2,67.5,398.2,70],[441.5,67.6,430.6,68.5,413.9,71],[458.6,68.9,447.4,69.5,429.9,72.1],[476.5,70.1,464.5,70.5,446.6,73.2],[494.7,71.4,482.7,71.4,464.1,74.2]],"560":[[524.7,91.9,512.4,94.4,501.8,98.5],[542.1,93.6,534.2,96.4,518.6,99.9],[560,95,553.3,97.4,532,101.2],[580.7,96.6,566.2,98.6,548.8,102.9],[598.1,97.7,589.7,100.3,573.4,103.9],[619.9,99.7,607.6,101.8,590.8,105.6],[653.5,101.6,637.3,103.4,612.6,107.3],[679.3,103.6,662.5,105,636.7,108.8],[705.6,105.5,688.2,106.5,661.4,110.5],[733,107.4,714.6,108,687.1,112.2],[761,109.4,742.6,109.4,714,113.6]]};
const rows=[];
for(const [m,v] of Object.entries(airTables))for(let i=0;i<4;i++)for(let j=0;j<6;j++)rows.push({kind:"air",m,x:[6,7,8,10,12,14][j],y:25+5*i,Q:v[i][2*j],P:v[i][2*j+1]});
for(const [m,v] of Object.entries(wetTables))for(let i=0;i<11;i++)for(let j=0;j<3;j++)rows.push({kind:"wet",m,x:5+i,y:[30,32,35][j],Q:v[i][2*j],P:v[i][2*j+1]});
const carnot=(te,tc)=>(te+273.15)/(tc-te);
const pred=rows.map(r=>{let k=r.kind==="air"?dry:wet, tcref=r.kind==="air"?47:37,tc=r.kind==="air"?r.y+12:r.y+7;
let anchor=rows.find(a=>a.kind===r.kind&&a.m===r.m&&a.x===7&&a.y===(r.kind==="air"?35:30));
let q3=anchor.Q*B(k.cap,r.x,r.y)/B(k.cap,anchor.x,anchor.y);
let cop3=k.cop*B(k.eir,k.ax,k.ay)/B(k.eir,r.x,r.y);
let cop3a=(anchor.Q/anchor.P)*B(k.eir,anchor.x,anchor.y)/B(k.eir,r.x,r.y);
let cop2=k.cop*carnot(r.x-2,Math.max(tc,25))/carnot(4.7,tcref);
return {...r,Q_C3_anchor:q3,P_C1:r.Q/k.cop,P_C2:r.Q/cop2,P_C3:r.Q/cop3,P_C3_anchor:r.Q/cop3a,COP:r.Q/r.P};});
const chiller={};for(let kind of ["air","wet"])for(let subset of ["all","12C"]){let a=pred.filter(r=>r.kind===kind&&(subset==="all"||r.x===12));chiller[kind+"_"+subset]={n:a.length,COP:range(a.map(r=>r.COP)),capacity_anchor_WAPE:wape(a.map(r=>r.Q),a.map(r=>r.Q_C3_anchor)),power_WAPE:Object.fromEntries(["P_C1","P_C2","P_C3","P_C3_anchor"].map(k=>[k,wape(a.map(r=>r.P),a.map(r=>r[k]))]))}}
const dryTables={"DR40":[[42],[72,41.9],[101.5,71.7,41.8],[130.8,101,71.4,41.8],[160.2,130,100.3,71,41.6]],"DR95":[[98.5],[163.3,97.9],[226.7,162,97.4],[289.7,224.6,160.6,96.7],[352.6,286.9,222.5,159.3,96.1]],"DR12":[[13.6],[24.5,13.7],[35.2,24.5,13.7],[45.9,35.1,24.5,13.8],[56.6,45.7,35.05,4.4,13.8]]};
const cooler=[];for(const [m,v] of Object.entries(dryTables))for(let i=0;i<5;i++)for(let j=0;j<v[i].length;j++){let tin=35+5*i,tout=tin-5,ta=25+5*j;cooler.push({m,tin,tout,ta,Q:v[i][j],LMTD:5/Math.log((tin-ta)/(tout-ta))})}
let coolerStats={};for(const m of Object.keys(dryTables)){let a=cooler.filter(r=>r.m===m),ref=a.find(r=>r.tin===45&&r.ta===30),ua=ref.Q/ref.LMTD;let test=a.filter(r=>r!==ref);coolerStats[m]={rated_UA:ua,UA_range:range(a.map(r=>r.Q/r.LMTD)),holdout_n:test.length,WAPE:wape(test.map(r=>r.Q),test.map(r=>r.LMTD*ua)),anomaly:a.filter(r=>r.tin===55&&r.ta===40).map(r=>({q:r.Q,expected:ua*r.LMTD}))}}
const rhoCp=1031.4*3.8;const flow=[];for(const t of [25,30,35,40]){const r=pred.find(r=>r.m==="DCF065DX-12FWW0"&&r.x===12&&r.y===t);for(const f of [.25,.5,1]){const q=f*r.Q, v=q/(rhoCp*6)*1000;flow.push({ambient:t,load_fraction:f,Q:q,flow_Ls:v,flow_min:16,flow_max:41.9,within_flow:v>=16&&v<=41.9,deltaT_at_min:q/(rhoCp*.016),catalog_deltaT_supported:q/(rhoCp*.016)>=4})}}
const hx=[];for(const cold of [5,9,12,15,17])for(const ratio of [.25,.5,1,2]){let hot=18,chs=12,C_h=1000/6,C_c=C_h*ratio,min=Math.min(C_h,C_c),max=Math.max(C_h,C_c),Cr=min/max,UA=250,ntu=UA/min,e=Cr===1?ntu/(1+ntu):(1-Math.exp(-ntu*(1-Cr)))/(1-Cr*Math.exp(-ntu*(1-Cr)));let upper=Math.max(0,Math.min(1000,C_h*(hot-cold-1.5),C_c*(hot-cold-1.5))),legacy=1000*clip((hot-cold-1.5)/6,0,1);let physical=Math.max(0,Math.min(upper,e*min*(hot-cold)));hx.push({cold,ratio,legacy,upper,physical,legacy_exceeds_pinch:legacy>upper+1e-9})}
const ps=t=>.61078*Math.exp(17.27*t/(t+237.3)),sat=t=>{let w=.62198*ps(t)/Math.max(101.325-ps(t),1e-4);return [1.006*t+w*(2501+1.86*t),w]},psy=(db,wb)=>{let w=clip(((2501-2.326*wb)*sat(wb)[1]-1.006*(db-wb))/(2501+1.86*db-4.186*wb),1e-5,.05);return [w,1.006*db+w*(2501+1.86*db)]};
const capfun=(out,rng,mw,ma,c,hi)=>{let tin=out+rng,cs=(sat(tin)[0]-sat(out)[0])/rng,ms=ma*cs/(mw*4.184),ntu=c*(mw/ma)**.4,x=Math.exp(-ntu*(1-ms)),eps=Math.abs(1-ms)>1e-6?(1-x)/(1-ms*x):ntu/(1+ntu);return [eps*ma*(sat(tin)[0]-hi),ntu]};
const solve=(q,mw,ma,c,wb,hi)=>bisect(t=>capfun(t,q/(mw*4.184),mw,ma,c,hi)[0]-q,wb-10,70);
const evap=(q,mw,ma,c,wb,wi,hi)=>{let out=solve(q,mw,ma,c,wb,hi),ntu=capfun(out,q/(mw*4.184),mw,ma,c,hi)[1],ho=hi+q/ma,hse=hi+(ho-hi)/(1-Math.exp(-ntu)),wse=sat(bisect(t=>sat(t)[0]-hse,-30,100,45))[1],wo=Math.min(wse+(wi-wse)*Math.exp(-ntu),sat(bisect(t=>sat(t)[0]-ho,-30,100,45))[1]);return {out,E:ma*Math.max(wo-wi,0)*3600,res:capfun(out,q/(mw*4.184),mw,ma,c,hi)[0]-q}};
const cal=(q,range,db,wb,out,lg)=>{let mw=q/(4.184*range),ma=mw/lg,[wi,hi]=psy(db,wb);return bisect(c=>out-solve(q,mw,ma,c,wb,hi),.05,20)};
let c0=cal(1600,5,35,24,28,1.25);
const pilot=[];for(const [g,s] of Object.entries(input)){let a=s.trim().split(/\r?\n/).slice(1);for(let line of a){let [tin,tout,db,rh,q,f,E]=line.split(",").map(Number),mw=q*1000/3600,Q=mw*4.184*(tin-tout),ma=-.0014*f*f+.1743*f-.7251,w=.62198*(rh/100)*ps(db)/(101.325-rh/100*ps(db)),h=1.006*db+w*(2501+1.86*db),wb=bisect(t=>((2501-2.326*t)*sat(t)[1]-1.006*(db-t))/(2501+1.86*db-4.186*t)-w,-30,db);if([tin,tout,db,rh,q,f,E].every(Number.isFinite)&&Q>0&&ma>0){let c=bisect(c=>capfun(tout,tin-tout,mw,ma,c,h)[0]-Q,.00001,50);pilot.push({g,key:line,tin,tout,db,rh,q,f,E,mw,Q,ma,wb,w,h,c,capacityResidual:capfun(tout,tin-tout,mw,ma,c,h)[0]-Q})}}}
let folds=[];for(const g of Object.keys(input)){let te=[...new Map(pilot.filter(r=>r.g===g).map(r=>[r.key,r])).values()],keys=new Set(te.map(r=>r.key)),tr=[...new Map(pilot.filter(r=>r.g!==g&&!keys.has(r.key)).map(r=>[r.key,r])).values()].filter(r=>Math.abs(r.capacityResidual)<1e-4),c=median(tr.map(r=>r.c));let p=te.map(r=>({key:r.key,actual_T:r.tout,actual_loss:r.E,canonical:evap(r.Q,r.mw,r.ma,c0,r.wb,r.w,r.h),fitted:evap(r.Q,r.mw,r.ma,c,r.wb,r.w,r.h)}));folds.push({g,n:p.length,train:tr.length,c,canonical_T_RMSE:rmse(p.map(r=>r.actual_T),p.map(r=>r.canonical.out)),fitted_T_RMSE:rmse(p.map(r=>r.actual_T),p.map(r=>r.fitted.out)),canonical_E_WAPE:wape(p.map(r=>r.actual_loss),p.map(r=>r.canonical.E)),fitted_E_WAPE:wape(p.map(r=>r.actual_loss),p.map(r=>r.fitted.E)),rows:p})}
const direct=[];for(let l of [.01,.05,.1,.5,1,1.2])for(let [db,wb] of [[-5,-6],[10,9],[25,15],[35,24],[45,30]]){let Q=1600*l,mw=1600/(4.184*5)*Math.max(.3,l),gd=1600/(4.184*5)/1.25,[wi,hi]=psy(db,wb),set=Math.max(wb+4,18),ma=gd;
if(solve(Q,mw,gd,c0,wb,hi)<set){let gmin=.15*gd;ma=solve(Q,mw,gmin,c0,wb,hi)<=set?gmin:bisect(a=>set-solve(Q,mw,a,c0,wb,hi),gmin,gd,40)}
let z=evap(Q,mw,ma,c0,wb,wi,hi);direct.push({l,db,wb,set,fan:ma/gd,Tout:z.out,evap_L_kWh:z.E/Q,energy_residual:z.res,miss_target:z.out>set+.01,below_wb:z.out<wb-.01,below_freezing:z.out<0})}
return {chiller,manufacturer_rows:pred,dry_cooler:coolerStats,dry_rows:cooler,flow,glycol:{rhoCp,pure:4180,flow_increase_pct:100*(4180/rhoCp-1),catalog_20pct_EG_dp_factor:1.20},hx,tower:{canonical_c:c0,pilot_rows:pilot.length,unbracketed:pilot.filter(r=>Math.abs(r.capacityResidual)>1e-4).length,airflow_range:range(pilot.map(r=>r.ma)),airflow_at_30_60_100:[30,60,100].map(f=>-.0014*f*f+.1743*f-.7251),folds,direct}};
}
console.log(JSON.stringify(audit(input),null,2));
