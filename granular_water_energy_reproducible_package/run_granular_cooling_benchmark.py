#!/usr/bin/env python3
"""Empirical water<->energy models for measured Aalborg 2022 evaporative cooler.

SOURCE (non-data-center, observed 30-s cooling-system data):
 https://zenodo.org/records/10780454

No synthetic/simulated data enter reported model results. Explicit input column
mapping is required to avoid confusing air-flow or thermal energy with water
withdrawal or electricity. See --inspect and --help.

Example:
 python run_granular_cooling_benchmark.py --inspect
 python run_granular_cooling_benchmark.py \
   --timestamp '<column>' --water '<measured water flow L/h>' \
   --electricity '<measured electrical power W>' --temp '<outdoor temp C>' \
   --humidity '<outdoor relative humidity pct>' --water-unit L/h \
   --electricity-unit W
"""
import argparse
import json
import re
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error

URL = 'https://zenodo.org/records/10780454/files/Dataset.csv?download=1'


def get_source(path: Path):
    if path.exists() and path.stat().st_size > 50000:
        return path
    import requests
    path.parent.mkdir(parents=True, exist_ok=True)
    r = requests.get(URL, timeout=150, stream=True)
    r.raise_for_status()
    with path.open('wb') as f:
        for ch in r.iter_content(chunk_size=1024*1024):
            if ch: f.write(ch)
    if path.stat().st_size < 100000:
        raise ValueError('Downloaded file unexpectedly small. Check Zenodo response.')
    return path


def load_csv(path):
    from csv import Sniffer
    with path.open('rb') as f:
        snippet = f.read(10000).decode('utf-8-sig', errors='replace')
    try: sep = Sniffer().sniff(snippet, delimiters=',;\t').delimiter
    except Exception: sep = ','
    d = pd.read_csv(path, sep=sep, low_memory=False, encoding='utf-8-sig')
    if len(d.columns) <= 2: 
        d = pd.read_csv(path, sep=None, engine='python', encoding='latin-1')
    return d


def parse_numbers(s):
    if pd.api.types.is_numeric_dtype(s): return pd.to_numeric(s, errors='coerce')
    return pd.to_numeric(s.astype(str).str.replace(' ', '', regex=False).str.replace(',', '.',regex=False), errors='coerce')


def parse_timestamp(d, col):
    s = d[col]
    if pd.api.types.is_numeric_dtype(s) and np.nanmedian(s) > 1e9:
        return pd.to_datetime(s, unit='s', errors='coerce')
    x = pd.to_datetime(s, errors='coerce', dayfirst=True)
    if x.notna().mean() < 0.7:
        x2 = pd.to_datetime(s, errors='coerce', dayfirst=False)
        if x2.notna().sum() > x.notna().sum(): x = x2
    return x


def metric(y, p):
    y=np.asarray(y,dtype=float);p=np.asarray(p,dtype=float)
    r = y-p
    keep=np.abs(y)>1e-8
    return {'n': len(y),'R2': float(r2_score(y,p)), 'MAE':float(mean_absolute_error(y,p)),
            'RMSE':float(np.sqrt(mean_squared_error(y,p))),
            'MAPE_pct':float(np.mean(np.abs(r[keep]/y[keep]))*100) if keep.any() else None,
            'MAPE_n_nonzero':int(keep.sum()),
            'WAPE_pct':float(100*np.abs(r).sum()/np.abs(y).sum()) if np.abs(y).sum() else None,
            'bias_mean_actual_minus_pred':float(r.mean()),
            'cov_residual_real':float(np.mean((r-r.mean())*(y-y.mean()))),
            'corr_residual_real':float(np.corrcoef(r,y)[0,1]) if np.std(r)>0 and np.std(y)>0 else None}


def select_days(d):
    # Select representative full days based on measured daily ambient conditions.
    agg = d.groupby(d.index.date).agg(temp=('temp_C','mean'), humidity=('rh_pct','mean'),
                                       water=('water_L_per_h','count'))
    perday = int(pd.Timedelta('1D')/pd.Timedelta('5min'))
    a=agg[agg['water']>=round(perday*0.75)].dropna(subset=['temp','humidity'])
    if len(a)<12: raise ValueError('Not enough complete measurement days for representative day holdouts')
    days = []
    for name, column, quantile in [('cool','temp',0.1),('typical','temp',0.5),('hot','temp',0.9),('humid','humidity',0.9)]:
        q=a[column].quantile(quantile)
        options=a.loc[~a.index.isin(days)]
        if name == 'humid':
            choice=(options[column]-q).abs().idxmin()
        else:
            choice=(options[column]-q).abs().idxmin()
        days.append(choice)
    return dict(zip(['cool','typical','hot','humid'], [str(x) for x in days]))


def process(raw, cfg):
    keys=['timestamp','water','electricity','temp','humidity']
    if any(not cfg[k] or cfg[k] not in raw.columns for k in keys):
        missing={k:cfg[k] for k in keys if not cfg[k] or cfg[k] not in raw.columns}
        raise ValueError(f'Explicit column mapping needed; missing/invalid: {missing}. Use --inspect.')
    d=pd.DataFrame({'time':parse_timestamp(raw,cfg['timestamp'])})
    for k in ['water','electricity','temp','humidity']:
        d[k]=parse_numbers(raw[cfg[k]])
    d=d.dropna(subset=['time']).set_index('time').sort_index()
    # Standardize to water flow (L/h), electrical demand (kW), temperature C, RH percent.
    # These convert only observed meter values, not modeled from assumptions.
    wu = cfg['water_unit'].lower().replace(' ','')
    eu = cfg['electricity_unit'].lower().replace(' ','')
    if wu in ('l/h','lph'): w=d['water']
    elif wu in ('l/min','lpm'): w=d['water']*60
    elif wu in ('l/s','lps'): w=d['water']*3600
    elif wu in ('m3/h','m³/h'): w=d['water']*1000
    else: raise ValueError('Unsupported water flow unit. Expected L/h, L/min, L/s, m3/h')
    if eu in ('kw',): e=d['electricity']
    elif eu in ('w',): e=d['electricity']/1000
    else: raise ValueError('Electricity input must be measured POWER W or kW. Do not supply cumulative energy.')
    d['water_L_per_h']=w;d['electricity_kW']=e
    d['temp_C']=d['temp'];d['rh_pct']=d['humidity']
    if cfg.get('airflow') and cfg['airflow'] in raw.columns:
        d['airflow']=parse_numbers(raw[cfg['airflow']])
    if cfg.get('pressure') and cfg['pressure'] in raw.columns:
        d['pressure']=parse_numbers(raw[cfg['pressure']])
    # 30-second records → 5-minute robust means; no fabricated observations.
    fields=['water_L_per_h','electricity_kW','temp_C','rh_pct']+[x for x in ['airflow','pressure'] if x in d]
    d=d[fields].resample('5min').mean()
    # Raw instrument data can have outages and sentinel values; reject suspicious measurements.
    d.loc[(d['water_L_per_h']<0)|(d['water_L_per_h']>1e6),'water_L_per_h']=np.nan
    d.loc[(d['electricity_kW']<0)|(d['electricity_kW']>1e5),'electricity_kW']=np.nan
    d.loc[(d['rh_pct']<0)|(d['rh_pct']>100),'rh_pct']=np.nan
    d=d.dropna(subset=['water_L_per_h','electricity_kW','temp_C','rh_pct'])
    d['hour_sin']=np.sin(2*np.pi*(d.index.hour+d.index.minute/60)/24)
    d['hour_cos']=np.cos(2*np.pi*(d.index.hour+d.index.minute/60)/24)
    d['day']=d.index.date.astype(str)
    return d


def run(d,out):
    out.mkdir(parents=True,exist_ok=True)
    days=select_days(d)
    train=d[~d['day'].isin(days.values())].copy()
    test=d[d['day'].isin(days.values())].copy()
    if len(train)<1000 or len(test)<96:
        raise ValueError(f'Insufficient samples: train={len(train)}, test={len(test)}')
    print('Train rows:',len(train),'Holdout rows:',len(test),'representative days:',days)
    model_metrics=[];all_predictions=[];all_importances=[]
    for label,target,main in [('energy_to_water','water_L_per_h','electricity_kW'),('water_to_energy','electricity_kW','water_L_per_h')]:
        sequence=[('linear_1_direct',[main]),
                  ('linear_2_plus_temp',[main,'temp_C']),
                  ('linear_3_plus_humidity',[main,'temp_C','rh_pct']),
                  ('linear_4_plus_hour',[main,'temp_C','rh_pct','hour_sin','hour_cos'])]
        optional=[x for x in ['airflow','pressure'] if x in d]
        if optional: sequence.append(('linear_5_plus_operation',[main,'temp_C','rh_pct','hour_sin','hour_cos']+optional))
        allfeatures=sequence[-1][1]
        learners=[(name,LinearRegression(),features) for name,features in sequence]
        learners += [('RF_all',RandomForestRegressor(n_estimators=140,min_samples_leaf=10,
                     max_features=0.8,n_jobs=-1,random_state=42),allfeatures),
                     ('GB_all',GradientBoostingRegressor(n_estimators=180,max_depth=3,
                     learning_rate=.05,min_samples_leaf=10,random_state=42),allfeatures)]
        for name,model,features in learners:
            model.fit(train[features],train[target]);pred=model.predict(test[features]);
            pred=np.maximum(pred,0)
            pdict={'direction':label,'model':name,**metric(test[target].to_numpy(),pred)}
            for daytype,day in days.items():
                ix=(test['day'].to_numpy()==day)
                pdict[f'{daytype}_MAE']=float(np.mean(np.abs(test[target].to_numpy()[ix]-pred[ix])))
            model_metrics.append(pdict)
            tmp=pd.DataFrame({'timestamp':test.index,'day':test['day'].values,'direction':label,
                              'model':name,'actual':test[target].values,'predicted':pred})
            all_predictions.append(tmp)
            if name in ('RF_all','GB_all'):
                for col,importance in zip(features,model.feature_importances_):
                    all_importances.append({'direction':label,'model':name,'feature':col,
                                            'native_importance':float(importance)})
    met=pd.DataFrame(model_metrics)
    pr=pd.concat(all_predictions,ignore_index=True)
    imp=pd.DataFrame(all_importances)
    met.to_csv(out/'metrics.csv',index=False)
    imp.to_csv(out/'native_feature_importance.csv',index=False)
    pr.to_csv(out/'holdout_predictions.csv',index=False)
    d.to_csv(out/'measured_5min_data.csv')
    with (out/'representative_days.json').open('w') as f: json.dump(days,f,indent=2)
    try:
        import matplotlib.pyplot as plt
        for direction in ('energy_to_water','water_to_energy'):
            sub=pr[pr.direction==direction]
            names=['linear_1_direct','linear_3_plus_humidity','RF_all','GB_all']
            fig, axes=plt.subplots(4,1,figsize=(12,10),sharex=False,layout='constrained')
            for ax, (kind,date) in zip(axes,days.items()):
                t=sub[sub.day==date]
                ref=t[t.model==names[0]]
                ax.plot(pd.to_datetime(ref.timestamp),ref.actual,'k-',lw=1.7,label='Observed')
                for model in names:
                    q=t[t.model==model]
                    ax.plot(pd.to_datetime(q.timestamp),q.predicted,lw=1.15,label=model)
                ax.set_title(f'{kind.capitalize()} day — {date}',loc='left')
                ax.grid(alpha=.2)
            axes[0].legend(ncol=5,fontsize=8,loc='best')
            axes[1].set_ylabel('Water flow (L/h)' if direction=='energy_to_water' else 'Electrical load (kW)')
            fig.savefig(out/f'{direction}_day_comparison.png',dpi=160)
            plt.close(fig)
    except ImportError:
        print('Matplotlib not installed; CSV outputs saved.')
    print('\nModel metrics:')
    print(met[['direction','model','R2','MAE','WAPE_pct','MAPE_pct']].round(3).to_string(index=False))
    return met,imp


def main():
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--file',default='Dataset.csv',help='Aalborg Zenodo CSV path, auto-download if absent')
    ap.add_argument('--output',default='granular_results')
    ap.add_argument('--inspect',action='store_true',help='Download and list actual column names and first records; no model fitting')
    for name in ['timestamp','water','electricity','temp','humidity','airflow','pressure']:
        ap.add_argument('--'+name,default=None)
    ap.add_argument('--water-unit',default='L/h')
    ap.add_argument('--electricity-unit',default='kW')
    a=ap.parse_args()
    source=get_source(Path(a.file))
    raw=load_csv(source)
    if a.inspect:
        print('Rows:',len(raw),'Columns:',len(raw.columns))
        print('Columns and first row:')
        print(raw.head(2).T.to_string(max_rows=100))
        print('\nSelect *measured* total evaporative-water flow, electrical power (not heat power), outdoor temperature, outdoor RH.')
        return
    d=process(raw,vars(a))
    run(d,Path(a.output))

if __name__=='__main__': main()
