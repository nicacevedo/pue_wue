// Reproduce small DP recurrence tests; Node.js, no dependencies.
function schedulerChecks(){
 // JS port of plan() state/action recurrence; independent brute enumerator uses complete action sequences.
 let seed=20261210;function rnd(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/2**32}
 const runs=160;let feasible=0,infeasible=0,disagree=0,maxGap=0,planViolation=0;
 function valid(s,h,t,L,H,LT,HT){return s>=L[t]&&s<=H[t]&&h>=LT[t]&&h<=HT[t]}
 function dp(cost,S,T,L,H,LT,HT){let a=new Map([["0,0",{cost:0,path:[]}]]);for(let t=0;t<cost.length;t++){let b=new Map;for(const [key,v] of a){const [s,h]=key.split(",").map(Number);for(let k=0;k<cost[t].length;k++)for(let g=0;g<2;g++){let i=s+k,j=h+g,c=v.cost+cost[t][k][g];if(i>S||j>T||!valid(i,j,t,L,H,LT,HT)||!Number.isFinite(c))continue;let id=i+","+j;if(c<(b.get(id)?.cost??Infinity))b.set(id,{cost:c,path:[...v.path,[k,g]]})}}a=b}return a.get(S+","+T)??null}
 function brute(cost,S,T,L,H,LT,HT){let best=Infinity;function go(t,s,h,c){if(t===cost.length){if(s===S&&h===T)best=Math.min(best,c);return}for(let k=0;k<cost[t].length;k++)for(let g=0;g<2;g++){let i=s+k,j=h+g;if(valid(i,j,t,L,H,LT,HT)&&Number.isFinite(cost[t][k][g]))go(t+1,i,j,c+cost[t][k][g])}}go(0,0,0,0);return best}
 for(let r=0;r<runs;r++){
  let N=5,S=Math.floor(rnd()*7),T=Math.floor(rnd()*6),arr=Array(N).fill(0),tr=Array(N).fill(0);for(let i=0;i<S;i++)arr[Math.floor(rnd()*N)]++;for(let i=0;i<T;i++)tr[Math.floor(rnd()*N)]++;
  const cum=a=>a.map((_,i)=>a.slice(0,i+1).reduce((s,v)=>s+v,0)),H=cum(arr),HT=cum(tr),delay=1+Math.floor(rnd()*3),td=1+Math.floor(rnd()*3),L=H.map((_,i)=>i===N-1?S:i>=delay?H[i-delay]:0),LT=HT.map((_,i)=>i===N-1?T:i>=td?HT[i-td]:0);
  const c=Array.from({length:N},()=>Array.from({length:3},()=>Array.from({length:2},()=>rnd()<.2?Infinity:Math.floor(rnd()*30)-5)));
  const a=dp(c,S,T,L,H,LT,HT),b=brute(c,S,T,L,H,LT,HT);
  if(Number.isFinite(b)){feasible++;if(!a){disagree++;continue}maxGap=Math.max(maxGap,Math.abs(a.cost-b));if(a.cost!==b)disagree++;let s=0,h=0;for(let t=0;t<N;t++){s+=a.path[t][0];h+=a.path[t][1];if(!valid(s,h,t,L,H,LT,HT))planViolation++}}else{infeasible++;if(a)disagree++}
 }
 return {runs,feasible,infeasible,disagree,maxGap,planViolation,seed:20261210,qualification:"JS port of the recurrence, independent exhaustive oracle; NOT execution of Python solver or cooling action-grid generation."}
}
console.log(JSON.stringify(schedulerChecks(),null,2));
