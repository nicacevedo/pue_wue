"""Independent, reproducible checks. Not a test of nicacevedo/pue_wue.
Python 3 standard library only. All equipment examples except SPEC and Gupta
coefficients are illustrative, not observations or recommended defaults.
Run: python reference_checks.py (writes results.json beside script).
"""
import json, math
from pathlib import Path

# SPECpower reported target-load levels 0,10,...,100% (not CPU utilization).
# Source URLs in source_register.tsv. Transcribed numeric benchmark results.
SPEC = {
    'NEC GT110b-S 2010': [25.8,30.8,35,38.6,42,44.9,48.1,51.1,54.2,57.9,60.9],
    'IEIT NF5180M7 2024': [150,252,301,349,397,466,514,576,657,773,869],
    'Dell R6725 2025': [135,256,307,357,411,466,524,562,611,662,711],
    'Dell R9815 2026': [140,229,274,317,359,391,420,457,510,574,631],
}
# Gupta et al. (2024), Table 1, L/kWh of generation; not marginal intensities.
COEFFICIENTS = {'coal':1.817,'hydro':22.675,'gas':0.795,'nuclear':2.309,'other':0.757,'petroleum':1.363,'solar':0.0,'wind':0.0}
def water_factor(mix):
    if set(mix)-set(COEFFICIENTS) or any(v<0 for v in mix.values()) or sum(mix.values())<=0:
        raise ValueError('Invalid fuel mix')
    return sum(v*COEFFICIENTS[k] for k,v in mix.items())/sum(mix.values())
def errors(y, p):
    e=[a-b for a,b in zip(p,y)]
    return {'rmse_W':math.sqrt(sum(x*x for x in e)/len(e)), 'mape_pct':100*sum(abs(x)/a for x,a in zip(e,y))/len(e), 'max_abs_W':max(map(abs,e))}
def wet_plant(it=1000, cop=5, c=5, latent=0.85):
    # kW; all CRAH fan and CHW pump losses enter the load in this example.
    # condenser pump losses enter the rejected heat; tower fan/UPS losses do not.
    fan, chw, cw, tower, outside_losses = 40,15,12,20,30
    qe=it+fan+chw
    ch=qe/cop
    qt=qe+ch+cw
    facility=it+fan+chw+cw+tower+outside_losses+ch
    evap=qt*3600/2440*latent # L/h, rho~1 kg/L
    makeup=evap*c/(c-1) # no drift case
    assert math.isclose(facility, qt+tower+outside_losses)
    assert math.isclose(makeup,evap+evap/(c-1))
    return {'IT_kW':it,'evaporator_kW':qe,'compressor_kW':ch,'tower_kW':qt,'facility_kW':facility,'PUE':facility/it,'evap_L_h':evap,'makeup_L_h':makeup,'site_consumptive_WUE':evap/it,'makeup_WUE':makeup/it,'tower_IT_only_underestimate_pct':100*(qt-it)/qt}
def direct_factor(t_f, mode):
    # Published regressions, per kWh heat; refuse extrapolation outside
    # conservative operating envelope (upper bound 80 F from 85 F/5 F example).
    if mode=='fixed_approach' and 30<=t_f<=80:
        return -0.0001896*t_f*t_f+0.03095*t_f+0.4442
    if mode=='fixed_cold' and 45<=t_f<85:
        return 0.0005112*t_f*t_f-0.04982*t_f+2.387
    raise ValueError('Outside selected regression domain')

def main():
    results={}
    rows=[]
    for name, y in SPEC.items():
        xs=[i/10 for i in range(11)]
        lin=[y[0]+(y[-1]-y[0])*u for u in xs]
        pw=[y[0]+(y[5]-y[0])*2*u if u<=.5 else y[5]+(y[-1]-y[5])*2*(u-.5) for u in xs]
        hold=[1,2,3,4,6,7,8,9]
        select=lambda a:[a[i] for i in hold]
        rows.append({'server':name,'idle_fraction':y[0]/y[-1], 'half_measured_W':y[5], 'half_linear_W':lin[5], 'linear_holdout':errors(select(y),select(lin)), 'three_point_holdout':errors(select(y),select(pw))})
    results['A01_SPEC_measured']=rows
    results['A02_wet_plant_illustrative']=wet_plant()
    results['A03_grid_illustrative']={}
    for name,mix in {'gas_wind':{'gas':.6,'wind':.4}, 'hydro_nuclear':{'hydro':.3,'nuclear':.3,'gas':.4}}.items():
        factor=water_factor(mix)
        results['A03_grid_illustrative'][name]={'factor_L_kWh':factor,'water_1000kWh_IT_at_PUE_1_3_L':1300*factor,'incorrect_IT_only_L':1000*factor}
    results['A04_polynomial']=[{'wetbulb_F':t,'fixed_approach_L_kWh_thermal':direct_factor(t,'fixed_approach'),'fixed_cold_L_kWh_thermal':direct_factor(t,'fixed_cold')} for t in (45,55,65,75,80)]
    # Two fixed facility archetypes; no ability to switch between them assumed.
    results['A05_wet_dry_illustrative']=[{'grid_L_kWh':g,'wet_total_L_kWh_IT':1.4+1.2*g,'dry_total_L_kWh_IT':1.45*g} for g in (0,1,5.6,8)]
    # Same job, same useful work, no autoscaling. Marginal facility energy per job = 1.2 kWh.
    results['A06_temporal_illustrative']=[{'hour':'now','job_facility_kWh':1.2,'price_USD_kWh':.06,'grid_water_L_kWh':3.0,'direct_job_water_L':.8,'cost_USD':1.2*.06,'total_water_L':.8+1.2*3.0},{'hour':'later','job_facility_kWh':1.2,'price_USD_kWh':.12,'grid_water_L_kWh':.3,'direct_job_water_L':.4,'cost_USD':1.2*.12,'total_water_L':.4+1.2*.3}]
    # Ratios must be weighted by denominators, not hours.
    pue=(100*1.5+900*1.1)/1000
    assert math.isclose(pue,1.14) and not math.isclose(pue,(1.5+1.1)/2)
    results['A07_ratio_aggregation']={'energy_weighted_PUE':pue,'arithmetic_mean':1.3}
    assert math.isclose(water_factor({'wind':1}),0)
    assert math.isclose(water_factor({'coal':1}),1.817)
    assert math.isclose(1.4/(1.45-1.2),5.6)
    assert wet_plant(c=6)['makeup_L_h']<wet_plant(c=3)['makeup_L_h']
    assert wet_plant(cop=6)['tower_kW']<wet_plant(cop=3)['tower_kW']
    for invalid in ({'gas':-1}, {'invalid':1}, {'gas':0}):
        try: water_factor(invalid)
        except ValueError: pass
        else: raise AssertionError('invalid mix accepted')
    results['assertions']='passed; reference calculations only'
    p=Path(__file__).with_name('results.json')
    p.write_text(json.dumps(results,indent=2)+'\n')
    print(json.dumps(results,indent=2))
if __name__=='__main__': main()
