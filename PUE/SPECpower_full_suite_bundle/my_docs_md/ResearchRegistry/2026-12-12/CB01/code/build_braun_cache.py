"""Vectorized acceleration of the pinned Braun lookup-table generator.
It uses the original constants, bisection counts, bounds, and psychrometrics.
Compare against the scalar production routine before accepting a generated table.
"""
from pathlib import Path
import numpy as np

CP_W, CAP, P_ATM=4.184,1600.,101.325
BR_L, BR_DB, BR_WB=np.linspace(.05,1,12),np.arange(-4.,47.,2.),np.arange(-6.,33.,1.)
def psychrometrics(tdb,twb,patm=P_ATM):
    tdb=np.asarray(tdb,dtype=float);twb=np.asarray(twb,dtype=float)
    p_sat=lambda t:.61078*np.exp(17.27*t/(t+237.3))
    p_sat_wb=p_sat(twb);w_sat_wb=.62198*p_sat_wb/np.maximum(patm-p_sat_wb,1e-4)
    num=(2501.-2.326*twb)*w_sat_wb-1.006*(tdb-twb);den=2501.+1.86*tdb-4.186*twb
    w_in=np.clip(num/np.maximum(den,1e-4),1e-5,.05);h_in=1.006*tdb+w_in*(2501.+1.86*tdb)
    return w_in,h_in

def h_sat(t,patm=P_ATM):
    p_sat=.61078*np.exp(17.27*t/(t+237.3));w=.62198*p_sat/np.maximum(patm-p_sat,1e-4);h=1.006*t+w*(2501.+1.86*t);return h,w

def bisect(f,lo,hi,it=50):
    lo,hi=np.broadcast_arrays(np.asarray(lo,float),np.asarray(hi,float))
    for _ in range(it):
        mid=.5*(lo+hi);neg=f(mid)<0;lo=np.where(neg,mid,lo);hi=np.where(neg,hi,mid)
    return .5*(lo+hi)

def qcapacity(tw_out,rng,m_w,m_a,c,h_in):
    tw_in=tw_out+rng;cs=(h_sat(tw_in)[0]-h_sat(tw_out)[0])/rng;m_star=m_a*cs/(m_w*CP_W);ntu=c*(m_w/m_a)**(1-.6);x=np.exp(-ntu*(1-m_star))
    with np.errstate(divide='ignore',invalid='ignore'):
        eps=np.where(np.abs(1-m_star)>1e-6,(1-x)/(1-m_star*x),ntu/(1+ntu))
    return eps*m_a*(h_sat(tw_in)[0]-h_in),ntu

def solve_tw(q,m_w,m_a,c,twb,h_in):
    rng=q/(m_w*CP_W);return bisect(lambda t:qcapacity(t,rng,m_w,m_a,c,h_in)[0]-q,twb-10.,70.)

def calibrate(lg=1.25):
    m_w=CAP/(CP_W*5.);g=m_w/lg;_,h=psychrometrics(35.,24.)
    c=bisect(lambda c:-solve_tw(CAP,m_w,g,c,24.,h)+28.,.05,20.)
    return m_w,g,c

def vectorized_table(control='setpoint',fmin=.3,floor=18.,app=4.):
    l,db,wb=np.meshgrid(BR_L,BR_DB,BR_WB,indexing='ij');wb=np.minimum(wb,db-.1);q=l*CAP
    m_w,g,c=calibrate();m_w=m_w*np.maximum(fmin,l);w_in,h_in=psychrometrics(db,wb);gmin=.15*g
    target=np.maximum(wb+app,floor);full=solve_tw(q,m_w,g,c,wb,h_in);low=solve_tw(q,m_w,gmin,c,wb,h_in)
    mid=bisect(lambda m:target-solve_tw(q,m_w,m,c,wb,h_in),np.full(q.shape,gmin),np.full(q.shape,g),40)
    m_a=np.where((control=='setpoint')&(full<target),np.where(low<=target,gmin,mid),g)
    tw=solve_tw(q,m_w,m_a,c,wb,h_in);_,ntu=qcapacity(tw,q/(m_w*CP_W),m_w,m_a,c,h_in);h_out=h_in+q/m_a;h_se=h_in+(h_out-h_in)/(1-np.exp(-ntu))
    inv=lambda h:bisect(lambda t:h_sat(t)[0]-h,np.full(q.shape,-30.),np.full(q.shape,100.),45)
    w_se=h_sat(inv(h_se))[1];w_out=np.minimum(w_se+(w_in-w_se)*np.exp(-ntu),h_sat(inv(h_out))[1]);evap=m_a*np.maximum(w_out-w_in,0.)*3600.
    return np.array([evap/q,m_a/g,tw])

if __name__=='__main__':
    import sys,json,time
    # The original source is supplied by the caller; no silent table generation from a different model.
    sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
    import refine_water_validation as rw
    out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True);checks=[];rng=np.random.default_rng(123)
    for floor in (18.,10.5):
        start=time.monotonic();tab=vectorized_table(floor=floor);cal=rw.calibrate(1.25)
        idx=[(i,j,k) for i in (0,5,11) for j,k in ((0,0),(8,15),(16,20),(25,38))]
        idx+=list(zip(rng.integers(0,12,24),rng.integers(0,26,24),rng.integers(0,39,24)))
        errors=[]
        for i,j,k in idx:
            l=BR_L[i];db=BR_DB[j];wb=min(BR_WB[k],db-.1);e,f,tw=rw.braun_hour(l*rw.CAP,db,wb,1.25,'setpoint',cal,setpoint=max(wb+4.,floor),flow_frac=max(.3,l),full=True)
            errors.append(np.abs(tab[:,i,j,k]-[e/(l*rw.CAP),f,tw]))
        err=np.max(errors,axis=0);assert np.all(err<1e-8),err
        name='braun_table_setpoint_fmin0.30'+('' if floor==18. else '_floor10.5')+'_wb1.npy';np.save(out/name,tab)
        checks.append(dict(floor=floor,n=len(idx),max_abs=err.tolist(),seconds=time.monotonic()-start));print(checks[-1],flush=True)
    (out/'braun_cache_checks.json').write_text(json.dumps(checks,indent=2))
