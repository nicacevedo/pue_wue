// Dimensionless transcription of cooling_sim.py L264-269; synthetic sensitivity, not measured.
function run(){
 const out=[];
 for(const [loop,dt,dp] of [['CHW',6,200],['CW',5,150],['CW+HX',5,220]])
 for(const exp of [0,2]){
 const k=dp/(.7*4180*dt), f=.3;
 let maxResidual=0,maxError=0,maxLast=0,overDesign=0;
 for(let i=0;i<=1000;i++){
 const q=i/1000;let v=q,prev;
 for(let j=0;j<4;j++){prev=v;v=Math.max(f,q+k*v**(exp+1))}
 const residual=Math.abs(v-Math.max(f,q+k*v**(exp+1)));
 let lo=f,hi=1.1;
 for(let j=0;j<70;j++){let m=(lo+hi)/2;if(m<Math.max(f,q+k*m**(exp+1)))lo=m;else hi=m}
 const exact=(lo+hi)/2;
 maxResidual=Math.max(maxResidual,residual);maxError=Math.max(maxError,Math.abs(v-exact));maxLast=Math.max(maxLast,Math.abs(v-prev)/v);
 if(v>1)overDesign++;
 }
 out.push({loop,exp,k,maxResidual,maxError,maxLast,overDesign,maximumInputAtDesign:1-k,minimumFlowPumpPowerFraction:f**(exp+1)});
 }
 return out;
}
console.log(JSON.stringify(run(),null,2));
