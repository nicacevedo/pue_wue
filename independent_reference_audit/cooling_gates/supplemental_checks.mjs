import fs from 'node:fs';
const p=process.argv[2]||'PUE/SPECpower_full_suite_bundle/Real Traces for Simulation/historical_inputs_2024.csv';
const rows=fs.readFileSync(p,'utf8').trim().split(/\r?\n/).slice(1).map(l=>l.split(','));
const sat=t=>.61078*Math.exp(17.27*t/(t+237.3));
const data=rows.map(r=>{let db=+r[3],wb=+r[4],ws=.62198*sat(wb)/(101.325-sat(wb)),w=((2501-2.326*wb)*ws-1.006*(db-wb))/(2501+1.86*db-4.186*wb),p=101.325*w/(.62198+w),dp=237.3*Math.log(p/.61078)/(17.27-Math.log(p/.61078)),t=db+1.5,rh=100*p/sat(t);return{t,dp,rh}});
let counts={};for(let high of [27,22])for(let rh of [50,70])counts[high+'C_'+rh+'RH']=data.filter(x=>x.t>=18&&x.t<=high&&x.dp>=-9&&x.dp<=15&&x.rh<=rh).length;
let water=[];for(let C of [3,4,6])for(let frac of [1e-5,5e-5]){let E=1.5,D=200*frac,B=E/(C-1)-D,M=E+B+D;water.push({C,frac,E,D,B,M,consumption:E+D,soluteResidual:M-C*(B+D)})}
console.log(JSON.stringify({n:data.length,counts,water},null,2));
