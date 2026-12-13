// Offline Node.js replay, repo-root invocation; inputs pinned to Git blob.
const fs=require('node:fs'),crypto=require('node:crypto');
function physical(raw){
 const ls=raw.replace(/^\uFEFF/,"").trim().split(/\r?\n/),head=ls.shift().split(";"),idx=Object.fromEntries(head.map((x,i)=>[x,i]));const wanted=["Vw_1","Vw_2","Vw_3","Flow_1","Flow_2",...Array.from({length:10},(_,i)=>"T_"+(i+1)),...[1,2,3,5,6,7,8,9,10].flatMap(i=>["RH_"+i,"AH_"+i])];const m=new Map();let prev=-Infinity;
 for(const l of ls){let x=l.split(";"),d=x[0],t=Date.UTC(+d.slice(6,10),+d.slice(3,5)-1,+d.slice(0,2),+d.slice(11,13),+d.slice(14,16));if(x.length!==head.length||t<prev)throw Error("source parse");prev=t;let z=Object.fromEntries(wanted.map(k=>[k,Number(x[idx[k]].replace(",","."))]));if(wanted.some(k=>x[idx[k]].trim()===""||!Number.isFinite(z[k])))throw Error("missing");if(!m.has(t))m.set(t,[]);m.get(t).push(z)}
 const es=T=>610.94*Math.exp(17.625*T/(T+243.04)),pv=(T,RH)=>es(T)*RH/100,w=(T,RH,p)=>.621945*pv(T,RH)/(p-pv(T,RH)),rho=(T,RH,p)=>(p-pv(T,RH))/(287.055*(T+273.15));
 const mean=a=>a.reduce((s,x)=>s+x,0)/a.length,sum=a=>a.reduce((s,x)=>s+x,0);
 const pressure=101325;
 function calc(z,a,b,f,loc,p){
  let T=j=>z["T_"+j],H=j=>z["RH_"+j],q=z["Flow_"+f];if(q<0||[a,b,loc].some(j=>H(j)<0||H(j)>100||T(j)<-20||T(j)>70))throw Error("sensor domain");
  const md=q*rho(T(loc),H(loc),p),delta=w(T(b),H(b),p)-w(T(a),H(a),p),v=md*delta;
  const tErr=t=>t>=10&&t<=40?.6:1,hErr=h=>h>=10&&h<=90?3:5,low=(j)=>w(T(j)-tErr(T(j)),Math.max(0,H(j)-hErr(H(j))),p),high=j=>w(T(j)+tErr(T(j)),Math.min(100,H(j)+hErr(H(j))),p);
  const minR=.95*q*rho(T(loc)+tErr(T(loc)),Math.min(100,H(loc)+hErr(H(loc))),p),maxR=1.05*q*rho(T(loc)-tErr(T(loc)),Math.max(0,H(loc)-hErr(H(loc))),p);
  const dl=low(b)-high(a),du=high(b)-low(a),bounds=[minR*dl,minR*du,maxR*dl,maxR*du];
  return [v,Math.max(0,v),Math.min(...bounds),Math.max(...bounds)]
 }
 let blocks=[],aherr={};for(const j of [1,2,3,5,6,7,8,9,10])aherr[j]=[0,0,0];
 const keys=[...m.keys()];for(let t=Math.ceil(keys[0]/3600000)*3600000;t<Math.floor(keys.at(-1)/3600000)*3600000;t+=3600000){let a=[];let ok=true;for(let i=0;i<60;i++){let z=m.get(t+i*60000);if(!z||z.length!==2){ok=false;break}a.push(...z)}let end=m.get(t+3600000);if(!ok||!end||end.length!==2)continue;let out={hour:new Date(t).toISOString().slice(0,16),day:new Date(t).toISOString().slice(0,10)};for(let i=1;i<=3;i++){let k="Vw_"+i;out[k]=end[0][k]-a[0][k];if(out[k]<-1e-8)ok=false}if(!ok)continue;
 for(const j of [1,2,3,5,6,7,8,9,10])for(const z of a){let v=z["AH_"+j],T=z["T_"+j],H=z["RH_"+j];aherr[j][0]+=Math.abs(v-1000*w(T,H,pressure));aherr[j][1]+=Math.abs(v-1000*pv(T,H)/(461.5*(T+273.15)));aherr[j][2]++}
 for(const [name,aa,bb,f,loc] of [["supply",7,6,1,8],["exhaust",1,2,2,3]]){let v=a.map(z=>calc(z,aa,bb,f,loc,pressure));for(const [i,k] of ["signed","positive","lower","upper"].entries())out[name+"_"+k]=mean(v.map(x=>x[i]));out[name+"_p95kPa"]=mean(a.map(z=>calc(z,aa,bb,f,loc,95000)[0]));out[name+"_p105kPa"]=mean(a.map(z=>calc(z,aa,bb,f,loc,105000)[0]));}blocks.push(out)}
 const split="2022-07-21",tr=blocks.filter(z=>z.day<split),te=blocks.filter(z=>z.day>=split),stats=[];
 function score(zs,y,x){let a=zs.map(z=>z[y]),p=zs.map(z=>z[x]),err=p.map((v,i)=>v-a[i]);return {n:zs.length,water_counter_total:sum(a),air_transfer_total:sum(p),WAPE_pct:sum(a)>0?100*sum(err.map(Math.abs))/sum(a):null,relative_bias_pct:sum(a)>0?100*sum(err)/sum(a):null,MAE:mean(err.map(Math.abs))}}
 for(const [name,y] of [["supply","Vw_2"],["exhaust","Vw_3"]]){
  const x=name+"_signed",xp=name+"_positive";const beta=Math.max(0,sum(tr.map(z=>z[xp]*z[y]))/sum(tr.map(z=>z[xp]**2)));
  const ymean=mean(tr.map(z=>z[y])),xmean=mean(tr.map(z=>z[xp])),slope=sum(tr.map(z=>(z[xp]-xmean)*(z[y]-ymean)))/sum(tr.map(z=>(z[xp]-xmean)**2)),intercept=ymean-slope*xmean;
  for(let z of blocks){z[name+"_scaled"]=beta*z[xp];z[name+"_affine"]=Math.max(0,intercept+slope*z[xp]);z[name+"_mean"]=ymean}
  for(const [splitname,zs] of [["train",tr],["test",te],["all",blocks]])for(const model of ["signed","positive","scaled","affine","mean","p95kPa","p105kPa"])stats.push({branch:name,split:splitname,model,...score(zs,y,name+"_"+model),fit_slope:beta,affine_slope:slope,affine_intercept:intercept});
 }
 const treatment=[];for(const [name,zs] of [["train",tr],["test",te],["all",blocks]]){let f=sum(zs.map(z=>z.Vw_1)),a=sum(zs.map(z=>z.Vw_2)),b=sum(zs.map(z=>z.Vw_3));treatment.push({period:name,n:zs.length,upstream_counter:f,supply_counter:a,exhaust_counter:b,apparent_product_to_feed:(a+b)/f,unclosed_counter:f-a-b,product_exceeds_feed_hours:zs.filter(z=>z.Vw_2+z.Vw_3>z.Vw_1+1e-8).length,feed_zero_hours:zs.filter(z=>z.Vw_1<1e-8).length})}
 const bands=[];for(const [name,y] of [["supply","Vw_2"],["exhaust","Vw_3"]])for(const [splitname,zs] of [["train",tr],["test",te]])bands.push({branch:name,split:splitname,n:zs.length,meter_below_air_lower:zs.filter(z=>z[y]<z[name+"_lower"]).length,meter_above_air_upper:zs.filter(z=>z[y]>z[name+"_upper"]).length,meter_inside_air_band:zs.filter(z=>z[y]>=z[name+"_lower"]&&z[y]<=z[name+"_upper"]).length,lower_total:sum(zs.map(z=>z[name+"_lower"])),upper_total:sum(zs.map(z=>z[name+"_upper"])),meter_total:sum(zs.map(z=>z[y]))});
 const byMonth=[];for(const month of new Set(blocks.map(z=>z.day.slice(0,7)))){let z=blocks.filter(x=>x.day.startsWith(month));byMonth.push({month,n:z.length,feed:sum(z.map(x=>x.Vw_1)),supply:sum(z.map(x=>x.Vw_2)),exhaust:sum(z.map(x=>x.Vw_3)),air_supply:sum(z.map(x=>x.supply_signed)),air_exhaust:sum(z.map(x=>x.exhaust_signed))})}
 // Coarser support: non-overlapping contiguous complete 3h windows, anchored at clock multiples of 3 hours.
 const by3=[];for(let i=0;i+2<blocks.length;i++){let x=blocks[i],y=blocks[i+1],z=blocks[i+2];let h=Date.parse(x.hour+"Z");if(+x.hour.slice(-5,-3)%3!==0||Date.parse(y.hour+"Z")-h!==3600000||Date.parse(z.hour+"Z")-h!==7200000)continue;let b={day:x.day,hour:x.hour};for(const k of Object.keys(x).filter(k=>!["day","hour"].includes(k)))b[k]=x[k]+y[k]+z[k];by3.push(b)}
 const coarse=[];for(const [name,y] of [["supply","Vw_2"],["exhaust","Vw_3"]])for(const [splitname,zs] of [["train",by3.filter(z=>z.day<split)],["test",by3.filter(z=>z.day>=split)]])if(zs.length)for(const mode of ["signed","positive","scaled","affine","mean"])coarse.push({branch:name,split:splitname,model:mode,...score(zs,y,name+"_"+mode)})
 return {raw_rows:ls.length,blocks,stats,treatment,bands,byMonth,coarse,humidity_semantics:Object.fromEntries(Object.entries(aherr).map(([k,a])=>[k,{MAE_against_g_per_kg_dry_air:a[0]/a[2],MAE_against_g_per_m3:a[1]/a[2]}]))}
}
const b=fs.readFileSync(process.argv[2]||'granular_water_energy_reproducible_package/Dataset.csv');const sha=crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex');if(sha!=='7c976aee7ca0266b9b82d1282973c3fcf609f5d9')throw Error('wrong blob');console.log(JSON.stringify(physical(b.toString('utf8')),null,2));
