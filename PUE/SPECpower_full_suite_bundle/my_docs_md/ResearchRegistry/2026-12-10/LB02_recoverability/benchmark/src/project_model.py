"""Fixed-IT comparison adapter for pue_wue baseline 8e09b86.
C1/C2/C3, W0-W4 coefficients from cooling_sim.py; direct vectorized Braun solve
instead of trilinear cached lookup, explicit residual and domain flags.
Not exact legacy simulator run: independent installed wet/dry capacities,
external IT, direct solve and explicit common tariffs. No changes to repository.
"""
import numpy as np
from scipy.optimize import brentq
from functools import lru_cache
RCP=4180.; CP=4.18; ETA_H=.7; ETA_M=.93
CURVES={
 'w':dict(cap=(.4007341,.001148568,.0001049504,.05574667,-.001646131,.0013232),eir=(.6287646,-.03024605,.0006137016,.01805826,.0001640653,-.0001113802),plr=(.09299787,.3244475,.5818753),y=(12.78,35.),x=(4.44,8.89),lo=.1,rating=(6.67,29.44),cop=6.1),
 'd':dict(cap=(1.0433825,.0407073,.0004506,-.0041514,-.0000886,-.0003467),eir=(.5961915,-.0099496,.0007888,.0004506,.0004875,-.0007623),plr=(.141,.655,.203),y=(12.7,51.67),x=(5.,10.),lo=.25,rating=(6.67,35.),cop=2.9)}

def ps(T): return .61078*np.exp(17.27*T/(T+237.3))
def hs(T,p=101.325):
    w=.62198*ps(T)/np.maximum(p-ps(T),1e-4)
    return 1.006*T+w*(2501+1.86*T),w

def psych(db,wb,p=101.325):
    ws=hs(wb,p)[1]
    w=np.clip(((2501-2.326*wb)*ws-1.006*(db-wb))/(2501+1.86*db-4.186*wb),1e-5,.05)
    return w,1.006*db+w*(2501+1.86*db)

def bisect(f,lo,hi,n=36):
    lo,hi=np.broadcast_arrays(np.asarray(lo,float),np.asarray(hi,float));lo=lo.copy();hi=hi.copy()
    for _ in range(n):
        mid=(lo+hi)/2; neg=f(mid)<0;lo=np.where(neg,mid,lo);hi=np.where(neg,hi,mid)
    return (lo+hi)/2

def qcap(t,rng,mw,ma,c,hin,p):
    cs=(hs(t+rng,p)[0]-hs(t,p)[0])/np.maximum(rng,1e-10); ms=ma*cs/(mw*CP); ntu=c*(mw/ma)**.4
    z=np.exp(np.clip(-ntu*(1-ms),-700,700));eps=np.where(np.abs(1-ms)>1e-6,(1-z)/np.where(np.abs(1-ms)>1e-6,1-ms*z,1),ntu/(1+ntu))
    return eps*ma*(hs(t+rng,p)[0]-hin),ntu

@lru_cache(None)
def calibration():
    mw=1/(CP*5);ma=mw/1.25;hin=psych(35,24)[1]
    return brentq(lambda c:qcap(28.,5.,mw,ma,c,hin,101.325)[0]-1,.05,20.)

def braun(Q,cap,db,wb,target,p=101.325,flow_frac=None,fan=None):
    """Same scaled e-NTU closure/calibration as legacy; exact direct solve.
    Airflow solved at target directly (equivalent nested bisection for monotone domain).
    """
    Q,db,wb,target,p=np.broadcast_arrays(Q,db,wb,target,p)
    active=Q>1e-8; q=np.maximum(Q,1e-7); mw_des=cap/(CP*5); ma_des=mw_des/1.25
    frac=np.maximum(.3,np.minimum(q/cap,1.)) if flow_frac is None else np.maximum(flow_frac,1e-8)
    mw=mw_des*frac; rng=q/(mw*CP); w,hin=psych(db,np.minimum(wb,db-.001),p); c=calibration()
    if fan is None:
        f=bisect(lambda f:qcap(target,rng,mw,ma_des*f,c,hin,p)[0]-q,np.full(q.shape,.15),np.ones_like(q),26)
    else:f=np.broadcast_to(fan,q.shape)
    ma=ma_des*f
    tw=bisect(lambda t:qcap(t,rng,mw,ma,c,hin,p)[0]-q,wb-10,np.full(q.shape,70.),32)
    _,ntu=qcap(tw,rng,mw,ma,c,hin,p); hout=hin+q/ma; hse=hin+(hout-hin)/(-np.expm1(-ntu))
    tse=bisect(lambda t:hs(t,p)[0]-hse,np.full(q.shape,-30.),np.full(q.shape,95.),32)
    tout=bisect(lambda t:hs(t,p)[0]-hout,np.full(q.shape,-30.),np.full(q.shape,95.),32)
    wo=np.minimum(hs(tse,p)[1]+(w-hs(tse,p)[1])*np.exp(-ntu),hs(tout,p)[1]);E=3600*ma*np.maximum(wo-w,0)
    return np.where(active,E,0),np.where(active,f,0),np.where(active,tw,wb),np.where(active,mw,0),np.where(active,rng,0)

def evap(Q,cap,m,db,wb,EB,f):
    w=wb-10.43;d=db-14.81;D=db-np.minimum(wb,db)
    E={0:EB,1:-.00095*cap+1.12522*Q,2:cap*(.00779-.01321*w+.02073*d)+1.10926*Q,3:cap*(-.00055+.00019*w+.00003*d)+Q*(1.12032-.02378*w+.03601*d),4:Q*(1.115+.0113*wb-.0025*D-.280*f+.0592*f*D)/1.119}[m]
    return np.where(Q>1e-8,np.maximum(E,0),0)

def biq(c,x,y): return c[0]+c[1]*x+c[2]*x*x+c[3]*y+c[4]*y*y+c[5]*x*y

def quad(c,r): return c[0]+c[1]*r+c[2]*r*r

def c_carnot(Te,Tc):return (Te+273.15)/(Tc-Te)

def chiller(q,kind,mc,db,wb,tw,cap,Ts,rng=5,domain='legacy'):
    a=CURVES[kind];tc=tw+rng+2 if kind=='w' else db+12
    if mc==1: return q/a['cop'],np.full_like(q,cap),np.zeros_like(q,dtype=bool)
    if mc==2: return q/(a['cop']*c_carnot(Ts-2,np.maximum(tc,25))/c_carnot(4.7,37 if kind=='w' else 47)),np.full_like(q,cap),np.zeros_like(q,dtype=bool)
    sink=tw if kind=='w' else db
    x=Ts if domain=='legacy' else np.clip(Ts,*a['x']);y=np.clip(sink,*a['y']);xa,ya=a['rating']
    capi=cap/4*biq(a['cap'],x,y)/biq(a['cap'],x,ya)
    eir=biq(a['eir'],x,y)/(a['cop']*biq(a['eir'],xa,ya)*quad(a['plr'],1.))
    need=np.clip(np.ceil(q/capi-1e-9),1,4);best=np.full_like(q,np.inf)
    for n in range(1,5):
        r=q/(n*capi); P=n*capi*eir*quad(a['plr'],np.maximum(r,a['lo']))*np.minimum(r/a['lo'],1.)
        best=np.minimum(best,np.where(n>=need,P,np.inf))
    flag=((Ts<a['x'][0])|(Ts>a['x'][1])|(sink<a['y'][0])|(sink>a['y'][1]))&(q>1e-8)
    return np.where(q>1e-8,best,0),4*capi,flag

def loop(q,dt,dp,cap,floor=.3,eta_h=ETA_H,eta_m=ETA_M):
    vdes=cap/(RCP*dt); v=np.maximum(floor*vdes,q/(RCP*dt-dp/eta_h));shaft=v*dp/eta_h
    return np.where(q>1e-8,v,0),np.where(q>1e-8,shaft,0),np.where(q>1e-8,shaft/eta_m,0)

def plant(db,wb,it,s,mc,water=0,hx=True,app=4,Ts=12,Dt=6,peak=1000,pressure=101.325,capshare=None,mech_only=False,boundary='legacy',domain='legacy'):
    """Independent plant capacities 1.2x each peak by default (dual full backup).
    capshare=(wet,dry) fractions of combined 1.2x peak alternative.
    boundary=legacy / waterSplit heat+overheads / cooling-only.
    Wet/dry allocations are of heat, not capacity. Fixed HX permission and approach.
    """
    db,wb,it,s,hx,app,pressure=np.broadcast_arrays(db,wb,it,s,hx,app,pressure)
    if boundary=='legacy':
        elec=it*1.02*1.03; hall=elec*(.4/(1.2*1.006*12*.65)); extra=30*peak/1000;tx=1.015;dpchw=200
        rated=peak*1.02*1.03*(1+.4/(1.2*1.006*12*.65))/(1-200/(ETA_H*RCP*Dt))*1.2
    elif boundary=='cooling-only':elec=it;hall=0*it;extra=0;tx=1;dpchw=0;rated=peak*1.2
    elif boundary=='watersplit':
        elec=it*(1/.95+1/.98-1+.02); hall=elec/.99*(500/(.8*1.01*5*1.293*273.15/(273.15+16))/1000);extra=0;tx=1;dpchw=200
        rated=peak*(1/.95+1/.98-1+.02)/.99*(1+500/(.8*1.01*5*1.293*273.15/(273.15+16))/1000)/(1-200/(ETA_H*RCP*Dt))*1.2
    else:raise ValueError(boundary)
    heat0=elec+hall if boundary!='watersplit' else elec/.99+hall
    vchw,sh,pchw=loop(heat0,Dt,dpchw,rated); Q=heat0+sh;dt=Q/np.maximum(RCP*vchw,1e-9)
    cw,cd=(rated,rated) if capshare is None else (rated*capshare[0],rated*capshare[1]);cr=cw*(1+1/6.1)/(1-150/(ETA_H*RCP*5))
    qw=s*Q;qd=(1-s)*Q
    wfree=lambda tw:np.clip((Ts+dt-tw-1.5)/np.maximum(dt,1e-9),0,1)
    fd=np.clip((Ts+dt-db-5)/np.maximum(dt,1e-9),0,1) if mc==3 and not mech_only else 0*Q
    fw=np.where(hx,wfree(wb+app),0) if mc>=2 and not mech_only else 0*Q
    econ=(hx & (wb+1.5<Ts+dt) & (mc==3) & (not mech_only)) | (fw>0)
    tw=wb+app; pw,capw,dw=chiller(qw*(1-fw),'w',mc,db,wb,np.maximum(tw,18),cw,Ts,domain=domain)
    pd,capd,dd=chiller(qd*(1-fd),'d',mc,db,wb,db,cd,Ts,domain=domain)
    def twr(pw):
        v,sh,p=loop(qw+pw,5,150,cr);qr=qw+pw+sh
        return qr,p,v
    qr,pcw,v=twr(pw);res=0*Q
    if mc==3:
        for _ in range(12):
            E,f,tw,mw,rng=braun(qr,cr,db,wb,np.maximum(wb+app,np.where(econ,Ts-1.5,18)),pressure)
            e0=econ;econ=econ&(wfree(tw)>0);fw=np.where(econ,wfree(tw),0)
            pw0=pw;pw,capw,dw=chiller(qw*(1-fw),'w',mc,db,wb,np.maximum(tw,18),cw,Ts,rng,domain=domain)
            qr,pcw,v=twr(pw);res=np.abs(pw-pw0)
            if np.max(res)<1e-5 and np.all(econ==e0):break
    E,f,twB,mw,rng=braun(qr,cr,db,wb,np.maximum(wb+app,np.where(econ,Ts-1.5,18)),pressure)
    if mc==3:tw=twB;ptfan=.01*cr*f**3
    else: ptfan=.01*qr
    pdfan=.02*qd*fd
    power=(elec+hall+pchw+pw+pd+pcw+ptfan+pdfan+extra)*tx
    ok=(qw<=cw+1e-7)&(qd<=cd+1e-7)&(qr<=cr+1e-7)
    if mc==3:ok=ok&(qw*(1-fw)<=capw+1e-7)&(qd*(1-fd)<=capd+1e-7)&~((qw*(1-fw)>1e-7)&(tw>32+1e-7))&(res<.1)
    ok=ok&np.isfinite(power)&np.isfinite(E)
    return dict(P=power,E=evap(qr,cr,water,db,wb,E,f),E0=E,Qrej=qr,Qload=Q,Pch_w=pw,Pch_d=pd,Pfan=ptfan+pdfan,Phall=hall,Ppump=pchw+pcw,ok=ok,phi_w=fw,phi_d=fd,Tcw=tw,f=f,mw=mw,rng=rng,domain=(dw|dd),residual=res,cap_w=np.broadcast_to(cw,Q.shape),cap_d=np.broadcast_to(cd,Q.shape),cap_rej=np.broadcast_to(cr,Q.shape))
