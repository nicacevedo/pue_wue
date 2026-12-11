// Standalone derivative spot checks, not equipment validation.
function check(){
 const rows=[];const tests=[];
 function add(label,f,g,z){let a=g(...z);for(let j=0;j<z.length;j++){let h=1e-5*Math.max(1,Math.abs(z[j])),u=z.slice(),v=z.slice();u[j]+=h;v[j]-=h;let fd=(f(...u)-f(...v))/(2*h),err=Math.abs(fd-a[j])/Math.max(1,Math.abs(fd),Math.abs(a[j]));if(!Number.isFinite(err)||err>1e-6)throw Error(label+" derivative mismatch "+j+" "+fd+" "+a[j]);rows.push({label,err})}}
 const bi=(a,s,t)=>a[0]+a[1]*s+a[2]*s*s+a[3]*t+a[4]*t*t+a[5]*s*t;
 const grad=(a,s,t)=>[a[1]+2*a[2]*s+a[5]*t,a[3]+2*a[4]*t+a[5]*s];
 const sets=[
 [[1.0433825,.0407073,.0004506,-.0041514,-.0000886,-.0003467],[.5961915,-.0099496,.0007888,.0004506,.0004875,-.0007623],[.141,.655,.203],2.9,35],
 [[.4007341,.001148568,.0001049504,.05574667,-.001646131,.0013232],[.6287646,-.03024605,.0006137016,.01805826,.0001640653,-.0001113802],[.09299787,.3244475,.5818753],6.1,29.44],
 [[.1785912,-.05900023,-.0005946963,.09297889,-.002841024,.004974221],[.524511,-.02850126,.000803472,.01893133,.0001151629,-.00009340642],[.2619878,.2393605,.4988306],6.1,29.44]];
 for(let [a,b,g,c,td] of sets){
 const G=r=>g[0]+g[1]*r+g[2]*r*r,K=c*bi(b,6.67,td)*G(1);
 const A=(s,t)=>340*bi(a,s,t)/bi(a,s,td);
 const Ag=(s,t)=>{let B=bi(a,s,t),H=bi(a,s,td),[Bs,Bt]=grad(a,s,t),[Hs]=grad(a,s,td);return [340*(Bs*H-B*Hs)/H**2,340*Bt/H]};
 const C=(s,t,r)=>K*r/(bi(b,s,t)*G(r));
 const Cg=(s,t,r)=>{let f=bi(b,s,t),[fs,ft]=grad(b,s,t),v=C(s,t,r);return [-v*fs/f,-v*ft/f,K*(g[0]-g[2]*r*r)/(f*G(r)**2)]};
 for(let s of [5.5,7,8])for(let t of [20,27,33])for(let r of [.35,.6,.9]){
 add("C3 continuous",C,Cg,[s,t,r]);add("native CAPFT",A,Ag,[s,t]);
 let q=.7*A(s,t);add("C3 fixed duty power",(s,t,q)=>q/C(s,t,q/A(s,t)),(s,t,q)=>{let a=A(s,t),r=q/a,c=C(s,t,r),[cs,ct,cr]=Cg(s,t,r),[as,at]=Ag(s,t);return [-q/c**2*(cs-cr*r*as/a),-q/c**2*(ct-cr*r*at/a),1/c-r*cr/c**2]},[s,t,q]);
 }
 }
 for(let s of [5,9,12])for(let t of [18,30,40]){const f=(s,t)=>.44*(s+271.15)/(t+285.15-(s+271.15));add("C2 unclamped",f,(s,t)=>{let U=s+271.15,V=t+285.15;return [.44*V/(V-U)**2,-.44*U/(V-U)**2]},[s,t]);}
 for(let s of [5,9,12])for(let t of [15,25,35])for(let q of [150,300,450]){let w=(s,t,q)=>-2.93493+.01208*q+.43867*s+.2507*t-4.56714e-6*q*q-.00891*s*s+.00182*t*t+7.81349e-4*q*s-5.40143e-4*q*t-.02117*s*t;add("Wang",w,(s,t,q)=>[.43867-.01782*s+7.81349e-4*q-.02117*t,.2507+.00364*t-5.40143e-4*q-.02117*s,.01208-9.13428e-6*q+7.81349e-4*s-5.40143e-4*t],[s,t,q]);}
 for(let n of [.2,.8,2,5])for(let c of [.1,.4,.9]){const f=(n,c)=>1-Math.exp(n**.22/c*Math.expm1(-c*n**.78));add("crossflow NTU",f,(n,c)=>{let h=n**.22/c,z=c*n**.78,F=h*Math.expm1(-z),Fn=.22*h/n*Math.expm1(-z)-h*Math.exp(-z)*.78*z/n,Fc=-h/c*Math.expm1(-z)-h*Math.exp(-z)*z/c;return [-Math.exp(F)*Fn,-Math.exp(F)*Fc]},[n,c]);}
 for(let d of [3,7,12,20]){for(let deg of [1,2,3]){let B=d=>40*d+(deg>=2?.2*d*d:0)+(deg>=3?-.001*d**3:0),Bp=d=>40+(deg>=2?.4*d:0)+(deg>=3?-.003*d*d:0);add("E capacity and reciprocal EIR",d=>20/B(d),d=>[-20*Bp(d)/B(d)**2],[d]);} }
 for(let U of [278,285])for(let V of [300,310])for(let q of [100,250,400]){const R=.025,S=.08,L=2,N=(U,V,q)=>R*q*q/U+S*V+(q+L)*(V/U-1),H=(U,q)=>1-R*q/U,f=(U,V,q)=>q*H(U,q)/N(U,V,q);add("Gordon-Ng simplified",f,(U,V,q)=>{let n=N(U,V,q),h=H(U,q),dn=[-(R*q*q+(q+L)*V)/U**2,S+(q+L)/U,2*R*q/U+V/U-1],dh=[R*q/U**2,0,-R/U];return dn.map((v,i)=>((i===2?1:0)*h+q*dh[i])/n-q*h*v/n**2)},[U,V,q]);}
 let counts={};for(let x of rows){counts[x.label]=(counts[x.label]||0)+1}return {n:rows.length,max_scaled_error:Math.max(...rows.map(x=>x.err)),counts,metric:"abs(fd-analytic)/max(1,abs(fd),abs(analytic)); central step 1e-5*max(1,abs(input)); tolerance 1e-6; smooth interior examples only"}
}
console.log(JSON.stringify(check(),null,2));
