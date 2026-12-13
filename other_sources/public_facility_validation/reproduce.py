"""Reproduce public-evidence arithmetic only; not a fitted water model."""
from pathlib import Path
import csv, json, statistics, argparse, urllib.request, hashlib, io
P=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--google-csv',type=Path);p.add_argument('--fetch-google',action='store_true');a=p.parse_args()
r=list(csv.DictReader((P/'esif_monthly_evidence.csv').open()));x=[float(v['air_thermal_kW_source_mean']) for v in r];y=[float(v['liquid_thermal_kW_source_mean']) for v in r];w=[float(v['water_fig4_visual_kgal']) for v in r];t=sum(w)*3.785411784;z=7776*.70
assert len(r)==12 and abs(t-5450.99296896)<1e-6
out={'evidence':'same-report arithmetic + source monthly summaries; not predictive validation','esif':{'water_approx_m3':t,'implied_report_water_m3':z,'difference_pct':100*(t/z-1),'JJA_fraction':sum(w[9:])/sum(w),'DJF_fraction':sum(w[3:6])/sum(w),'air_mean_kW_unweighted':statistics.mean(x),'liquid_mean_kW_unweighted':statistics.mean(y),'liquid_share_of_means':sum(y)/(sum(x)+sum(y)),'monthly_liquid_fraction_range':[min(b/(a+b) for a,b in zip(x,y)),max(b/(a+b) for a,b in zip(x,y))]}}
if a.google_csv or a.fetch_google:
 raw=a.google_csv.read_bytes() if a.google_csv else urllib.request.urlopen('https://raw.githubusercontent.com/DumitruAndriuta/data-centre-water-energy/cf21b32febfa56ef57f3e63a095909f59fe02d57/data/panel_water_merged_2022_2025.csv',timeout=30).read();sha=hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest();assert sha=='be2e368989be93a7f6cda9972289343c8c49bee7',sha
 rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))));v=[float(q['consumption_Mgal'])/float(q['withdrawal_Mgal']) for q in rows if int(q['year'])==2025 and float(q['withdrawal_Mgal'])>=10];out['google']={'n_location_years':len(rows),'n_2025_ge_10_Mgal':len(v),'min':min(v),'median':statistics.median(v),'max':max(v),'git_blob_sha1':sha}
print(json.dumps(out,indent=2,allow_nan=False))
