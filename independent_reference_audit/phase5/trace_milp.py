import numpy as np, json
from scipy.optimize import milp, Bounds, LinearConstraint
# H800 Spot jobs in Alibaba job_info_df.csv lines 200001–201000, blob f2a0dcbc26b5a1a047e49a7efa886e86ec9cde32.
# Columns: job id, submit seconds, duration seconds, worker count. Each worker requests 8 GPUs (assumption per-worker).
jobs=np.array([[427786,6253147,15295,1],[427787,6253163,16178,1],[427788,6253267,15175,1],[427790,6258308,135,2],[427792,6259732,277,2],[427797,6268848,493,1],[427798,6268900,8003,1],[427801,6269859,7044,1],[427802,6270714,6189,1],[427803,6277275,29924,1],[427804,6277594,29605,1],[427818,6278795,28404,1]])
price=np.array([.08295,.08087,.08001,.07994,.08056,.08313,.08824,.09055,.08705,.08501,.08438,.08417,.08403,.08414,.08404,.08525,.08775,.09061,.09351,.09667,.09919,.09264,.08601,.08347])
# 15-minute discrete grid; artificial deadline slack following rounded release and duration. Fixed homogeneous fleet, no scaling.
dt=900; H=96; origin=jobs[:,1].min(); release=np.ceil((jobs[:,1]-origin)/dt).astype(int); dur=np.ceil(jobs[:,2]/dt).astype(int); gpu=jobs[:,3]*8
pr=np.repeat(price,4)
results=[]
for capacity in [16,24,32,48]:
 for slack in [0,2,4,8]:
  end=np.minimum(release+dur+4*slack,H)
  actions=[(j,s) for j in range(len(jobs)) for s in range(release[j],end[j]-dur[j]+1)]
  A=np.zeros((len(jobs)+H,len(actions)));c=[]
  for i,(j,s) in enumerate(actions):
   A[j,i]=1; A[len(jobs)+s:len(jobs)+s+dur[j],i]=gpu[j];c.append(.25*gpu[j]*pr[s:s+dur[j]].sum())
  lo=np.r_[np.ones(len(jobs)),np.zeros(H)];hi=np.r_[np.ones(len(jobs)),np.full(H,capacity)]
  r=milp(c,integrality=np.ones(len(actions)),bounds=Bounds(0,1),constraints=LinearConstraint(A,lo,hi),options={'time_limit':20,'mip_rel_gap':0})
  item=dict(capacity=capacity,slack_h=slack,status=int(r.status),message=r.message)
  if r.x is not None:
   chosen=[(j,s) for v,(j,s) in zip(r.x,actions) if v>.5];load=np.zeros(H)
   for j,s in chosen:load[s:s+dur[j]]+=gpu[j]
   assert len(chosen)==len(jobs) and len(set(j for j,s in chosen))==len(jobs) and load.max()<=capacity
   item.update(objective=float(r.fun),gap=float(r.mip_gap),peak=int(load.max()),delay_h=float(sum(s-release[j] for j,s in chosen)/4),starts=[(int(jobs[j,0]),int(s)) for j,s in chosen])
  results.append(item)
print(json.dumps({'jobs':len(jobs),'actual_GPU_hours':float(np.dot(gpu,jobs[:,2])/3600),'rounded_GPU_hours':float(np.dot(gpu,dur)/4),'results':results},indent=2))
