"""Equation-faithful compact transcription of WaterSplit hybrid_model.py,
commit 504dd4b179de5f9f58345486487518ad56bc9480, MIT license.
Keep original quirks, then offer explicitly labeled sensitivity options.
Not native whole-job scheduler. Source: https://github.com/LukeJYK/IPDPS26_WaterSplit
Copyright (c) 2026 Yankai Jiang. See LICENSE-WaterSplit.txt.
"""
import numpy as np

def fan(m,rho,dp,eta): return m/rho*dp/eta/1000

def pump(m,dp,eta,rho=1000): return dp*m/(1000*eta*rho)

def airrho(T,p=101325): return 1.293*(p/101325)*273.15/(273.15+T)

def wet_cop(r,T): return np.maximum(20+.008840*T*T-8.528931*r*r+9.885294*r-.760621*T+.084615*r*T,1.5)

def dry_cop(r,T): return np.maximum(2.5+.002*T*T-4.5*r*r+3.5*r-.15*T+.1*r*T,1.5)

def wue(wb,method=1):
    F=wb*9/5+32
    if method==1: x=1.5*(6e-5*F**3-.01*F**2+.61*F-10.4)
    elif method==2: x=1.3*(-.0001896*F**2+.03095*F+.4442)
    else: raise ValueError(method)
    return np.maximum(x,.05)

def hybrid(wb,s,it,method=1,db=None,variant='original'):
    """Returns exact original PUE/WUE and terms, arrays broadcast; variants NOT authors' results."""
    wb,s,it=np.broadcast_arrays(wb,s,it)
    ups=it/.95-it; pdu=it/.98-it; light=.02*it
    load=(it+ups+pdu+light)/.99
    qw=load*s; qd=load*(1-s)
    pshared=fan(load/(1.01*5),airrho(16),500,.8)
    cw=wet_cop(s,wb+3)*.89
    cd=dry_cop(1-s,wb+10 if variant!='DB+10' else np.asarray(db)+10)*.89
    pw=qw/cw; pd=qd/cd
    pwloop=pump(qw/(4.2*(5/.9)),143658,.7)
    pdloop=pump(qd/(4.2*(5/.9)),143658,.7)
    pdfan=fan(qd/(1.01*5),1.2,500,.8)
    qr=qw+pw
    pct=pump(qr/(4.2*5),208660,.7)
    ptfan=fan(qr/4/3600,airrho(wb),500,.8)
    if variant=='fan mass balance': ptfan=fan((qr/(4.2*5))/4,airrho(wb),500,.8)
    if variant=='shared fan only': pdfan=0*qd
    P=it+ups+pdu+light+pshared+pw+pd+pwloop+pdloop+pct+ptfan+pdfan
    E=wue(wb,method)*qr
    return dict(P=P,E=E,Qrej=qr,Qload=load,Pch_w=pw,Pch_d=pd,Pfan=ptfan,Phall=pshared+pdfan,Ppump=pwloop+pdloop+pct,ok=np.ones_like(P,dtype=bool),phi_w=0*P,phi_d=0*P,cop_w=cw,cop_d=cd)

if __name__=='__main__':
    d=hybrid(30.,0.,1.); print(f'PUE: {d["P"]:.3f}\nWUE: {d["E"]:.3f} L/kWh')
