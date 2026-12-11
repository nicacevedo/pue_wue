"""Independent transcription of canonical synthetic-day P3-W1-C1/C2 action grids.
Validated against repository's stored DP cost, blob d50802f10e1b76f6ed55331a9690b917d0757c86.
C3/W0/W4 excluded (Braun lookup tables not locally accessible)."""
from benchmark import *
def native(day,dx=.005,mc=1):
 h=np.arange(24);bump=lambda c,w:np.exp(-(np.minimum(abs(h-c),24-abs(h-c))/w)**2/2);unit=lambda v:v/v.sum();cyc=lambda m,a:m+a*np.cos(2*np.pi*(h-15)/24)
 db,wb={'hot-dry':(cyc(33,8),cyc(19,2)),'hot-humid':(cyc(31,4),cyc(25,1.5)),'mild':(cyc(13,5),cyc(8,2)),'shoulder':(cyc(18,4),cyc(12,1.5)),'cold':(cyc(3,4),cyc(0,2))}[day]
 base=.30+.08*bump(13,4)+.10*bump(10,1.5)+.10*bump(20,2);inf=.30+.40*bump(21,2.5);a=3.6*(.5*unit(bump(18,1.5))+.5*unit(bump(1,1.5)))
 price=np.array([.10]*6+[.12,.16,.16,.10]+[.05]*5+[.08,.14]+[.24]*4+[.18,.12,.12]);
 cpu=[(900,.655,[.2497,1.0553,.2623,.4607]),(900,.420,[.1934,1.8615,.5036,.1114]),(150,.209,[.446,.7982,.3884,.2451])]
 gi=[(1024,.0703,[.9212,.1631,.1065,-.0488]),(512,.3157,[.6272,.4366,.5118,-.212]),(256,.1933,[.5437,.2818,.5348,-.0477]),(256,.2034,[.5953,.2517,.6786,-.3096])]
 gt=[(1024,.3138,.0484,[.6023,.3062,.6286,-.2247]),(512,.151,.042,[.4552,.569,.2192,.2964])]
 def frac(x,c):u=np.clip(x-.1,0,None);return c[0]+c[1]*np.minimum(x,.1)+c[2]*u+c[3]*u*u
 def it(x,g,q):return sum(n*p*frac(x,c) for n,p,c in cpu)+1.5*(sum(n*p*frac(q,c) for n,p,c in gi)+sum(n*np.where(g,p*frac(1.,c),idle) for n,p,idle,c in gt))
 ka=.4/(1.2*1.006*12*.65);rcp=4180;eta=.7;motor=.93;gain=lambda dp,dt:1/(1-dp/(eta*rcp*dt));peak=it(1.,1,inf).max();CAP=1.2*1.07*1.02*1.03*(1+ka)*gain(200,6)*peak;wet=CAP*.5;dry=CAP*.5;rejcap=wet*(1+1/6.1)*gain(150,5)
 def loop(Q,dt,dp,design):
  v=Q/(rcp*dt)
  for _ in range(4):v=np.maximum(.3*design,(Q+v*dp/eta)/(rcp*dt))
  return v,v*dp/eta
 x=base[:,None]+dx*np.arange(round((.8-base.min())/dx)+1);over=x>.8+1e-9;x=np.minimum(x,.8)[:,:,None,None];g=np.array([0,1])[None,None,:,None];s=np.linspace(0,1,11)[None,None,None,:];db=db[:,None,None,None];wb=wb[:,None,None,None]
 P=1.07*it(x,g,inf[:,None,None,None]);Q=P*1.02*1.03;fan=ka*Q;v,p=loop(Q+fan,6,200,CAP/(rcp*6));qp=Q+fan+p;dt=qp/(rcp*v);qw=s*qp;qd=(1-s)*qp
 def one(hx):
  free=np.clip((12+dt-(wb+5.5))/dt,0,1) if hx and mc==2 else 0
  carnot=lambda Te,Tc:(Te+273.15)/(Tc-Te)
  cw=6.1 if mc==1 else 6.1*carnot(10,np.maximum(wb+11,25))/carnot(4.7,37)
  cd=2.9 if mc==1 else 2.9*carnot(10,np.maximum(db+12,25))/carnot(4.7,47)
  pw=qw*(1-free)/cw;pd=qd/cd;q0=qw+pw;vc,wc=loop(q0,5,150,rejcap/(rcp*5));wc=np.where(q0>0,wc,0);qr=q0+wc
  pf=(Q+pw+pd+wc/motor+.01*qr+fan+p/motor+30)*1.015
  water=np.where(qr>0,np.maximum(-.00095*rejcap+1.12522*qr,0),0)/1000
  cost=price[:,None,None,None]*pf+13.5*water
  ok=(qw<=wet)&(qd<=dry)&(qr<=rejcap)&(pf<=2550)&~over[:,:,None,None]
  return np.where(ok,cost,np.inf),water,pf
 c,w,pf=one(False)
 if mc==2:
  c2,w2,p2=one(True);use=c2<c-1e-6;c=np.where(use,c2,c);w=np.where(use,w2,w);pf=np.where(use,p2,pf)
 hi=np.round(np.cumsum(a)/dx).astype(int);lo=np.r_[np.zeros(12,int),hi[:12]];lo[-1]=hi[-1];lt=np.r_[np.zeros(23,int),20];ht=np.full(24,20)
 return c,w,pf,(lo,hi,lt,ht)
refs={'hot-dry':(7018.942354962564,6585.171351563085),'hot-humid':(7018.942354962564,6673.198909269691),'mild':(7018.942354962564,6002.093854532664),'shoulder':(7018.942354962564,6190.42471777316),'cold':(7018.942354962564,5909.892392749583)}
if __name__=='__main__':
 out=[]
 for day,ref in refs.items():
  for mc in [1,2]:
   c,w,p,b=native(day,mc=mc);red=c.min(3);d=solve(red,b,'DP');m=solve(red,b,'HiGHS',limit=5);err=d['objective']-ref[mc-1];r={'day':day,'combo':f'P3-W1-C{mc}','stored_cost':ref[mc-1],'DP':d,'HiGHS':m,'stored_difference':err};out.append(r);print(day,mc,err,m['status'],m['objective'],m['gap'],round(d['seconds'],3),round(m['seconds'],3),flush=True)
 pathlib.Path(__file__).with_name('native_results.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
