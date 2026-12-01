from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p = Path(__file__).parent
h = pd.read_csv(p/'cooling_sim_hourly.csv')
s = pd.read_csv(p/'cooling_sim_water_sensitivity.csv')
for day, d in h[h.combo.eq('P3-W0-C3')].groupby('day', sort=False):
    fig, a = plt.subplots(2, 2, figsize=(13, 8))
    for c, label in [('P_IT','IT power'), ('Q_plant','Heat to plant'), ('Q_rej','Tower rejection')]: a[0,0].plot(d.hour,d[c],label=label)
    a[0,0].set_title('Power and heat (kW)'); a[0,0].legend()
    for c, label in [('V_chw','Chilled-water loop'), ('V_cw','Condenser-water loop')]: a[0,1].plot(d.hour,d[c],label=label)
    a[0,1].set_title('Circulating water (m³/h; reused)'); a[0,1].legend()
    for c, label in [('V_wd','Withdrawal'), ('V_cons','Evaporation'), ('V_dis','Discharge')]: a[1,0].plot(d.hour,d[c],label=label)
    a[1,0].set_title('Water losses and replacement (m³/h)'); a[1,0].legend()
    for c, label in [('P_IT','IT'), ('P_cool','Cooling'), ('P_other','Other and losses')]: a[1,1].plot(d.hour,d[c],label=label)
    a[1,1].plot(d.hour,d.P_fac,'k--',label='Facility total'); a[1,1].set_title('Facility power accounting (kW)'); a[1,1].legend()
    for x in a.flat: x.set_xlabel('Hour'); x.grid(alpha=.25)
    fig.suptitle(f'{day}: P3–W0–C3, setpoint fan, COC = 4'); fig.tight_layout(); fig.savefig(p/f'{day}_accounting.png',dpi=140); plt.close(fig)
fig, ax=plt.subplots(1,2,figsize=(12,4))
for model,d in s.groupby('water_model',sort=False): ax[0].plot(d.day,d.V_cons,'o-',label=model)
ax[0].set(title='Evaporation on the same reference schedule',ylabel='m³/day'); ax[0].legend(fontsize=8)
d=s[s.water_model.eq('W0 setpoint')]
for c in (3,4,6): ax[1].plot(d.day,d[f'V_wd_C{c}'],'o-',label=f'COC {c}')
ax[1].set(title='Withdrawal at different cycles of concentration',ylabel='m³/day'); ax[1].legend()
for a in ax: a.grid(alpha=.25)
fig.tight_layout(); fig.savefig(p/'water_sensitivity.png',dpi=140); plt.close(fig)
print('Max hourly water balance residual (m³/h):', (h.V_wd-h.V_cons-h.V_dis).abs().max())
print('Max hourly power balance residual (kW):', (h.P_fac-h.P_IT-h.P_cool-h.P_other).abs().max())
print('Infeasible cooling hours:', (~h.ok).sum())
