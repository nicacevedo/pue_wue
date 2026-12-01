"""Reproduce annual rolling-origin water/energy plots from the prior experiments.

Requires the climate proxy CSV and original source code packaged in
water_energy_climate_proxy_results.zip in the same directory.
Note: weather covariates are station MULTIYEAR CLIMATE normals, not year-specific weather.
The prediction target is actual withdrawal (ML) or facility electricity (MWh).

Creates annual expanding-window tests for 2022, 2023, 2024 (16 sites/year).
All predictions use target-year observed opposite variable, therefore they are
conditional estimations not genuinely forward energy/water forecasts.
"""
from pathlib import Path
import zipfile
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter

ROOT=Path(__file__).resolve().parent
with zipfile.ZipFile(ROOT/'water_energy_climate_proxy_results.zip') as z:
    # To import exactly the same preprocessing that generated original predictions.
    for fn in ('water_energy_study_v2.py','run_water_energy_study.py'):
        if not (ROOT/fn).exists(): (ROOT/fn).write_bytes(z.read(fn))
from water_energy_study_v2 import make_pipeline

PANEL=pd.read_csv(ROOT/'facility_energy_water_with_climate_proxies.csv')
PANEL=PANEL[(PANEL.operator=='Meta') & PANEL.lag_withdrawal_ml.notna() & PANEL.lag_energy_mwh.notna()].copy()
IMPORT=pd.read_csv(ROOT/'climate_proxy_rf_gb_native_importance_full.csv')
PRED_2024=pd.read_csv(ROOT/'climate_proxy_test_predictions.csv')
CLIMATE=['climate_mean_temp_c','climate_mean_rh_pct','climate_mean_dewpoint_c','climate_mean_monthly_precip_mm','climate_mean_wind_kmh']
PAIR={'withdrawal_ml':('energy_mwh','lag_withdrawal_ml','lag_energy_mwh'),
      'energy_mwh':('withdrawal_ml','lag_energy_mwh','lag_withdrawal_ml')}
SELECTED_MODELS=['Linear: direct only','Linear: + target lag','Linear: + all inputs','RF: all inputs','GB: all inputs']
MODEL_LINES=['-','--','-.',':',(0,(5,1,1,1))]
MODEL_MARKERS=['o','s','D','^','v']
# use Matplotlib default color cycle; no custom palette
MODEL_COLORS=[plt.rcParams['axes.prop_cycle'].by_key()['color'][i] for i in range(5)]
PRETTY={'energy_mwh':'Current electricity (GWh)', 'withdrawal_ml':'Current withdrawal (ML)',
'lag_withdrawal_ml':'Previous withdrawal (ML)','lag_energy_mwh':'Previous electricity (GWh)',
'climate_mean_rh_pct':'Humidity normal (%)',
'climate_mean_wind_kmh':'Wind-speed normal (km/h)',
'climate_mean_dewpoint_c':'Dew-point normal (°C)',
'climate_mean_temp_c':'Temperature normal (°C)',
'longitude_deg':'Longitude (°)', 'latitude_deg':'Latitude (°)'}
SCALE_X={'energy_mwh':1000,'lag_energy_mwh':1000}
SCALE_Y={'withdrawal_ml':1,'energy_mwh':1000}
YLABEL={'withdrawal_ml':'Water withdrawal (ML)','energy_mwh':'Facility electricity (GWh)'}
COHORT='Meta 2024 chronological holdout'

def configs(target):
    direct,lag_y,lag_x=PAIR[target]
    full=[direct,lag_y,'year','latitude_deg','longitude_deg',lag_x]+CLIMATE
    allf=full+['site','country']
    specs={
       'Linear: direct only':(LinearRegression(),full[:1]),
       'Linear: + target lag':(LinearRegression(),full[:2]),
       'Linear: + all inputs':(LinearRegression(),full),
       'RF: all inputs':(RandomForestRegressor(n_estimators=300,min_samples_leaf=3,max_features=1.0,random_state=42,n_jobs=-1),allf),
       'GB: all inputs':(GradientBoostingRegressor(n_estimators=100,max_depth=2,learning_rate=.05,min_samples_leaf=4,random_state=42),allf),
    }
    return specs

def fit_models(train,target):
    out={}
    for name,(est,features) in configs(target).items():
        mod=make_pipeline(est,features)
        mod.fit(train[features],train[target])
        out[name]=(mod,features)
    return out

def top_numeric_features(target,n=5):
    s=IMPORT[(IMPORT.cohort==COHORT)&(IMPORT.target==target)&(IMPORT.weather_proxy==True)]
    grp=s.groupby('feature').importance.mean().sort_values(ascending=False)
    return [f for f in grp.index if f not in ['site','country','year']][:n],grp

def verify_existing(pred_frame):
    original={'Linear: direct only':'Linear 01:',
              'Linear: + target lag':'Linear 02:',
              'Linear: + all inputs':'Linear 11:',
              'RF: all inputs':'RF all-in',
              'GB: all inputs':'GB all-in'}
    raw=PRED_2024[(PRED_2024.cohort==COHORT)&(PRED_2024.weather_proxy==True)]
    for target in PAIR:
        sample=pred_frame[(pred_frame.year==2024)&(pred_frame.target==target)]
        for lab,contains in original.items():
            if contains.startswith('Linear'):
                other=raw[(raw.target==target)&raw.model.str.startswith(contains)]
            else:other=raw[(raw.target==target)&raw.model.eq(contains)]
            a=sample[sample.model==lab].set_index('site').sort_index().prediction
            b=other.set_index('site').sort_index().predicted
            err=np.max(abs(a-b))
            if err>0.01:raise AssertionError(f'2024 not matching prior experiment: {target} {lab} {err}')
    print('Verified 2024 predictions reproduce prior experiments (max difference <0.01).')

def build():
    predrows=[];fits={};samples={}
    for target in PAIR:
        for testyear in [2022,2023,2024]:
            train=PANEL[(PANEL.year>=2021)&(PANEL.year<testyear)].copy()
            test=PANEL[PANEL.year==testyear].copy()
            assert len(test)==16 and len(train)=={2022:11,2023:27,2024:43}[testyear]
            modelmap=fit_models(train,target)
            fits[(target,testyear)]=modelmap
            samples[(target,testyear)]=test
            for m,(mod,feature) in modelmap.items():
                yh=mod.predict(test[feature])
                for site,act,pred in zip(test.site,test[target],yh):
                    predrows.append(dict(target=target,year=testyear,site=site,model=m,actual=float(act),prediction=float(pred),n_train=len(train)))
    df=pd.DataFrame(predrows)
    verify_existing(df)
    df.to_csv(ROOT/'water_energy_rolling_predictions_2022_2024.csv',index=False)
    return df, fits, samples

def axes_style(ax):
    ax.grid(alpha=.16,linewidth=.7);ax.set_axisbelow(True)
    ax.spines['top'].set_visible(False);ax.spines['right'].set_visible(False)
    ax.tick_params(labelsize=9)

def draw_legend(fig, has_actual=True):
    handles=[]
    if has_actual:
        handles.append(Line2D([],[],color='0.2',marker='o',markersize=6,linewidth=0,label='Observed'))
    for m,c,mark,ls in zip(SELECTED_MODELS,MODEL_COLORS,MODEL_MARKERS,MODEL_LINES):
        handles.append(Line2D([],[],color=c,marker=mark,markersize=5,linestyle=ls,label=m,linewidth=1.6))
    fig.legend(handles=handles,loc='lower center',ncol=3,frameon=False,fontsize=10,bbox_to_anchor=(.5,.025))

def chart_scatter(target,df,samples):
    importances,im=top_numeric_features(target)
    fig,ax=plt.subplots(2,3,figsize=(15.2,9.0),dpi=145)
    axs=ax.flatten()
    fig.suptitle(('WATER' if target=='withdrawal_ml' else 'ENERGY')+' • observed vs model predictions',fontsize=17,fontweight='bold',x=.06,y=.985,ha='left')
    fig.text(.06,.952,'Same 16 Meta facilities in 2024 • model outputs vs the five highest-ranked numerical inputs • all models shown',fontsize=10,color='0.45')
    # First plot: 2022-24 expanding-window annual means (same 16 sites each year)
    a=axs[0]
    xyears=[2022,2023,2024]
    yobs=df[df.target==target].drop_duplicates(['year','site']).groupby('year').actual.mean().reindex(xyears).values / SCALE_Y[target]
    a.plot(xyears,yobs,color='0.18',marker='o',ms=7,linewidth=2.5,label='Observed')
    for m,c,mk,ls in zip(SELECTED_MODELS,MODEL_COLORS,MODEL_MARKERS,MODEL_LINES):
        d=df[(df.target==target)&(df.model==m)].groupby('year').prediction.mean().reindex(xyears).values /SCALE_Y[target]
        a.plot(xyears,d,color=c,marker=mk,markersize=5,linewidth=1.7,linestyle=ls)
    a.set_title('Annual mean • rolling holdout',fontsize=11,fontweight='bold')
    a.set_xticks(xyears);a.set_xlim(2021.85,2024.15)
    a.set_ylabel(YLABEL[target]);axes_style(a)
    # 2024 actual/holdout predictions aligned by test site
    data=samples[(target,2024)].set_index('site')
    pivot=df[(df.year==2024)&(df.target==target)].pivot(index='site',columns='model',values='prediction')
    for ii,f in enumerate(importances):
        a=axs[ii+1]
        xs=data[f]/SCALE_X.get(f,1)
        y=data[target]/SCALE_Y[target]
        a.scatter(xs,y,color='0.15',s=40,marker='o',alpha=.85,zorder=7,edgecolors='white',linewidth=.4)
        for m,c,mk in zip(SELECTED_MODELS,MODEL_COLORS,MODEL_MARKERS):
            a.scatter(xs,pivot.loc[data.index,m]/SCALE_Y[target],s=27,marker=mk,color=c,alpha=.7,edgecolors='none')
        a.set_title(f'{ii+1}. {PRETTY.get(f,f)}',fontsize=11,fontweight='bold')
        a.set_xlabel(PRETTY.get(f,f))
        a.set_ylabel(YLABEL[target] if ii in (0,3) else '')
        axes_style(a)
    fig.text(.06,.158,'Dots are facility-level 2024 holdout values; each model uses all its inputs (not solely the x-axis variable).',fontsize=9,color='0.45')
    fig.text(.06,.137,'Time series uses separate expanding fits: train on prior years, test on 2022/23/24; training n = 11/27/43.',fontsize=9,color='0.45')
    fig.text(.06,.116,'Climate variables are multiyear station averages, fixed across years at a site; not actual annual weather.',fontsize=9,color='0.45')
    draw_legend(fig)
    fig.subplots_adjust(left=.07,right=.985,top=.88,bottom=.225,hspace=.48,wspace=.33)
    out=ROOT/f'{target}_predictions_vs_inputs.png';fig.savefig(out,dpi=180,bbox_inches='tight');plt.close(fig)
    return importances

def pdp_one(mod,feat,ref,grid):
    # Batch counterfactual points so trees predict once, rather than in 70 expensive calls.
    if feat not in ref.columns:
        return np.repeat(float(np.mean(mod.predict(ref))),len(grid))
    batch=pd.concat([ref.assign(**{feat:v}) for v in grid],ignore_index=True)
    pred=np.asarray(mod.predict(batch),dtype=float)
    return pred.reshape(len(grid),len(ref)).mean(axis=1)

def chart_pdp(target,fits,samples,ranked):
    fig,axs=plt.subplots(1,5,figsize=(20,3.9),dpi=145)
    sample=samples[(target,2024)]
    maps=fits[(target,2024)]
    for ii,f in enumerate(ranked):
        a=axs[ii];vals=sample[f].to_numpy(dtype=float)
        vals=np.sort(np.unique(vals))
        # Each line is one-feature partial dependence averaged across the 2024 test covariates;
        # avoid outside of observed data range, but combinations can still be counterfactual.
        gr=np.linspace(vals.min(),vals.max(),70)
        for m,c,ls in zip(SELECTED_MODELS,MODEL_COLORS,MODEL_LINES):
            mod,ft=maps[m];yg=pdp_one(mod,f,sample[ft],gr)/SCALE_Y[target]
            a.plot(gr/SCALE_X.get(f,1),yg,color=c,linestyle=ls,linewidth=1.8,alpha=.96)
        a.scatter(sample[f]/SCALE_X.get(f,1),sample[target]/SCALE_Y[target],s=24,color='0.2',alpha=.62,zorder=4)
        a.set_title(f'{ii+1}. {PRETTY.get(f,f)}',fontsize=10,fontweight='bold')
        a.set_xlabel(PRETTY.get(f,f));a.set_ylabel(YLABEL[target] if ii==0 else '')
        axes_style(a)
    title='WATER' if target=='withdrawal_ml' else 'ENERGY'
    fig.suptitle(f'{title} • one-input model response (partial dependence)',fontsize=16,fontweight='bold',x=.02,y=1.12,ha='left')
    fig.text(.02,1.005,'Lines: change only this input, averaging predictions over the 2024 test facilities. Gray points: observed outcomes.',color='0.45',fontsize=9)
    fig.text(.02,-.095,'Climate normals and location are correlated; these curves are model descriptions, NOT isolated causal effects.',color='0.45',fontsize=9)
    draw_legend(fig)
    fig.subplots_adjust(left=.047,right=.994,top=.81,bottom=.35,wspace=.33)
    out=ROOT/f'{target}_one_input_model_response.png';fig.savefig(out,dpi=180,bbox_inches='tight');plt.close(fig)

def main():
    rolling,fits,samples=build()
    for target in PAIR:
        ranked=chart_scatter(target,rolling,samples)
        chart_pdp(target,fits,samples,ranked)
        print(target,ranked)
    with open(ROOT/'water_energy_plot_notes.txt','w') as f:
        f.write('Data: Meta facility-year panel 2021-24 with city climate normals (NOT year-specific measured weather).\n')
        f.write('2024 scatter: exact same 16 facilities and original fitted models/results as prior climate-proxy experiment.\n')
        f.write('Annual plot: mean over the same 16 facilities for 2022-24; each prediction from fit using 2021..year-1 only.\n')
        f.write('Caution: contemporaneous other variable measured (energy for water predictions, water for energy predictions).\n')
        f.write('Time-series training counts 2022=11, 2023=27, 2024=43; 2022 estimates unstable/underpowered.\n')
        f.write('In scatter panels all predictions use complete fitted inputs; x-axis is not the single input to the model.\n')
        f.write('In PDP panels only chosen numerical input changes, all other covariates remain observed test values; lines are not causal.\n')
        f.write('Linear stages: direct only, +lagged target, +all 11 numeric features, alongside RF and GB with 13 predictors.\n')
        for target in PAIR:f.write(target+' top five: '+','.join(top_numeric_features(target)[0])+'\n')
    print('Files written:',*(x.name for x in ROOT.glob('*model_response.png')),sep='\n')

if __name__=='__main__':main()
