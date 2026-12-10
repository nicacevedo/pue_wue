"""Replay the published flow split and pump/fan submodels. Outlet temperatures from saved predictions, not independent model runs. Do not represent as native full-plant execution."""
from pathlib import Path
import sys,numpy as np,pandas as pd
r=Path(__file__).parent; D=Path(sys.argv[1]); a=pd.read_csv(D/'cc_out_mod_physical.csv'); exp=pd.read_csv(D/'cc_out_exp.csv');assert np.allclose(a.qc,exp.qc)
q=a.qc;qd=q*(1-a.Rp);qwp=q*a.Rp;qws=qd*a.Rs;qw=qwp+qws
# Native final mixer uses entire dry branch; mass-conserving alternative removes series flow.
Td=a.Tdc_out.fillna(a.Tcc_in); Tw=a.Twct_out.fillna(a.Tcc_in)
native=(qd*Td+qw*Tw)/(qd+qw);correct=((qd-qws)*Td+qw*Tw)/q
# MATLAB arguments checks with floor/ceil and one installed cooler of each type.
dvalid=((a.Tamb>=np.floor(.99*3))&(a.Tamb<=np.ceil(1.01*50))&(a.Tdc_in>=np.floor(.99*25))&(a.Tdc_in<=np.ceil(1.01*55))&(qd>=np.floor(.99*6))&(qd<=np.ceil(1.01*24))&(a.wdc>=np.floor(.99*11))&(a.wdc<=np.ceil(1.01*99.18)))
wvalid=((a.Tamb>=np.floor(.99*3))&(a.Tamb<=np.ceil(1.01*50))&(a.HR>=np.floor(.99))&(a.HR<=np.ceil(1.01*99))&(a.Twct_in>=np.floor(.99*25))&(a.Twct_in<=np.ceil(1.01*55))&(qw>=np.floor(.99*6))&(qw<=np.ceil(1.01*24))&(a.wwct>=np.floor(.99*21))&(a.wwct<=np.ceil(1.01*93.4161)))
pd_=np.where(dvalid,np.maximum(0,np.polyval([-.0002431,.04761,-2.2,48.63,-295.6],a.wdc))/1000,0);pw=np.where(wvalid,np.maximum(0,np.polyval([.4118,-11.54,189.4],a.wwct))/1000,0);pp=np.maximum(0,np.polyval([.1461,5.763,-38.32,227.8],q))/1000
out=pd.DataFrame(dict(row=np.arange(len(a)),Rp=a.Rp,Rs=a.Rs,qc=q,qdc_replay=qd,qwct_replay=qw,qdc_saved=a.qdc,qwct_saved=a.qwct,flow_naive=qd+qw,flow_corrected=qd-qws+qw,Tmix_native=native,Tmix_corrected=correct,Tmix_saved=a.Tcc_out,Tcond_in_saved=a.Tc_in,Tcond_in_measured=exp.Tc_in,Pdry_replay=pd_,Pwet_replay=pw,Ppump_replay=pp,Pdry_saved=a.Ce_dc,Pwet_saved=a.Ce_wct,Ppump_saved=a.Ce_c,Ptotal_replay=pd_+pw+pp,Ptotal_saved=a.Ce,Ptotal_measured=exp.Ce))
out.to_csv(r/'solhycool_component_replay.csv',index=False)
for x,y in [('qdc_replay','qdc_saved'),('qwct_replay','qwct_saved'),('flow_naive','qc'),('flow_corrected','qc'),('Tmix_native','Tmix_saved'),('Tmix_native','Tcond_in_saved'),('Tmix_corrected','Tcond_in_saved'),('Tmix_native','Tcond_in_measured'),('Tmix_corrected','Tcond_in_measured'),('Pdry_replay','Pdry_saved'),('Pwet_replay','Pwet_saved'),('Ppump_replay','Ppump_saved'),('Ptotal_replay','Ptotal_saved'),('Ptotal_replay','Ptotal_measured')]:
 e=out[x]-out[y];print(x,y,'MAE',e.abs().mean(),'max',e.abs().max(),'WAPE',100*e.abs().sum()/out[y].abs().sum())
