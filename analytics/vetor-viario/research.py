"""Avaliação retrospectiva por UF e semana, com ablação e validação cronológica."""
import json
from time import perf_counter
from xgboost import XGBRegressor
from pathlib import Path
import argparse
import hashlib

import duckdb
import numpy as np
import pandas as pd
from lightgbm import LGBMRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import PoissonRegressor
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.metrics import mean_poisson_deviance
from sklearn.cluster import KMeans, DBSCAN
from sklearn.decomposition import PCA
import statsmodels.api as sm

from infractions_pilot import STATES, REGIONS


def features(panel):
    panel=panel.sort_values(["uf","week"]).copy()
    for key,col in [('qty','lag_qty'),('speed','lag_speed')]:
        panel[col]=np.log1p(panel.groupby('uf')[key].shift().where(panel.groupby('uf')['observed'].shift().eq(7)))
    for col in ['crashes','serious']:
        g=panel.groupby('uf')[col]
        panel[col+'_prev']=g.shift()
        panel[col+'_avg']=g.transform(lambda s:s.shift().rolling(8).mean())
    panel['quarter']=panel.week.dt.quarter
    angle=2*np.pi*panel.week.dt.dayofyear/365.25
    panel['sin'],panel['cos']=np.sin(angle),np.cos(angle)
    return panel


def evaluate(frame, previous, checkpoint):
    output = list(previous)
    done={(r['target'],r['fold'],r['south'],r['model'],r['group']) for r in output}
    for target in ['crashes','serious']:
        history = [target+'_prev', target+'_avg']
        for start,end in [('2025-04-07','2025-07-07'),('2025-10-06','2026-01-05'),
                          ('2026-03-02','2026-06-01')]:
            for spatial in [False, True]:
                train = frame[frame.week.lt(start)]
                test = frame[frame.week.ge(start) & frame.week.lt(end)]
                if spatial:
                    train = train[~train.uf.isin(REGIONS['Sul'])]
                    test = test[test.uf.isin(REGIONS['Sul'])]
                def record(name, group, prediction):
                    if (target,start,spatial,name,group) in done:
                        return
                    y = test[target].to_numpy()
                    prediction = np.maximum(np.asarray(prediction), 1e-8)
                    weekly=pd.Series(abs(y-prediction),index=test.week).groupby(level=0).mean().to_numpy()
                    rng=np.random.default_rng(518)
                    starts=rng.integers(len(weekly),size=(400,int(np.ceil(len(weekly)/3))))
                    sampled=weekly[(starts[:,:,None]+np.arange(3))%len(weekly)].reshape(400,-1)[:,:len(weekly)]
                    lo,hi=np.quantile(sampled.mean(axis=1),[.025,.975])
                    output.append(dict(mae_ci_low=float(lo),mae_ci_high=float(hi),target=target, fold=start, south=spatial, model=name, group=group,
                        n=len(y), mae=float(abs(y-prediction).mean()), rmse=float(np.sqrt(np.mean((y-prediction)**2))),
                        deviance=float(mean_poisson_deviance(y,prediction))))
                record('Média móvel 8 semanas','base',test[target+'_avg'])
                record('Constante UF','base',test.uf.map(train.groupby('uf')[target].mean()).fillna(train[target].mean()))
                seasonal = train.groupby(['uf','quarter'])[target].mean()
                record('Sazonal UF','base',[seasonal.get((uf,q),train[target].mean()) for uf,q in zip(test.uf,test.quarter)])
                for group,cols in {'A':history,'B':history+['lag_qty','lag_speed'],
                        'C':history+['sin','cos'],'D':history+['lag_qty','lag_speed','sin','cos']}.items():
                    x = train[cols]
                    for name, model in [('Poisson',make_pipeline(StandardScaler(),PoissonRegressor(alpha=.1))),
                        ('XGBoost',XGBRegressor(objective='count:poisson',n_estimators=60,max_depth=3,n_jobs=2,random_state=42)),
                        ('RF',RandomForestRegressor(n_estimators=35,min_samples_leaf=12,random_state=42,n_jobs=2)),
                        ('HistGradientBoosting',HistGradientBoostingRegressor(loss='poisson',max_iter=60,max_leaf_nodes=10,random_state=42)),
                        ('LightGBM',LGBMRegressor(objective='poisson',n_estimators=60,num_leaves=10,verbosity=-1,n_jobs=2,random_state=42))]:
                        if (target,start,spatial,name,group) in done:
                            continue
                        before=perf_counter()
                        model.fit(x, train[target])
                        record(name,group,model.predict(test[cols]))
                        output[-1]['seconds']=perf_counter()-before
                        if name=='RF' and group=='D':
                            for col,importance in zip(cols,model.feature_importances_):
                                output[-1]['importance_'+col]=float(importance)
                    temporary=checkpoint.with_suffix('.tmp')
                    temporary.write_text(json.dumps(output),encoding='utf8')
                    temporary.replace(checkpoint)
                    if (target,start,spatial,'Binomial negativa',group) in done:
                        continue
                    scale = StandardScaler().fit(x)
                    model = sm.GLM(train[target],sm.add_constant(scale.transform(x)),family=sm.families.NegativeBinomial(alpha=1)).fit()
                    record('Binomial negativa',group,model.predict(sm.add_constant(scale.transform(test[cols]),has_constant='add')))
    temporary=checkpoint.with_suffix(".tmp")
    temporary.write_text(json.dumps(output),encoding="utf8")
    temporary.replace(checkpoint)
    return output


def run(root, warehouse, dest):
    dest.mkdir(parents=True,exist_ok=True)
    con = duckdb.connect()
    manifest=json.loads((warehouse/'manifest.json').read_text(encoding='utf8'))
    files=[str(next(warehouse.glob('*/'+r['sha256']+'.parquet'))) for r in manifest]
    con.read_parquet(files).create_view('records')
    daily=con.sql("""select day,uf,sum(qty) qty,sum(case when code in ('74550','74630','74710') then qty else 0 end) speed
        from records group by all""").df()
    audit=con.sql("""select count(*) as rows,count(*)-count(distinct fingerprint) as repeated_or_missing,
        count(*) filter(where fingerprint is null) as missing_id,count(*) filter(where day is null or qty is null or qty<1) as bad,
        count(*) filter(where br is null or km is null or km<0) as missing_location,
        count(*) filter(where hour is null or hour not between 0 and 23) as bad_hour from records""").df().iloc[0].astype(int).to_dict()
    daily.day=pd.to_datetime(daily.day)
    if audit['bad'] or not daily.uf.isin(STATES).all():
        raise ValueError('Revisar datas, quantidade ou UF')
    crashes=pd.concat([pd.read_csv(f,sep=';',encoding='latin1',usecols=['id','uf','data_inversa','mortos','feridos_graves'])
                       for f in sorted(root.glob('datatran*.csv'))])
    if crashes.id.duplicated().any() or crashes[['id','mortos','feridos_graves']].isna().any().any():
        raise ValueError('Revisar ocorrências')
    crashes['day']=pd.to_datetime(crashes.data_inversa)
    crashes['serious']=crashes.mortos.gt(0)|crashes.feridos_graves.gt(0)
    dates=pd.date_range(daily.day.min(),daily.day.max())
    idx=pd.MultiIndex.from_product([dates,STATES],names=['day','uf'])
    data=daily.set_index(['day','uf']).reindex(idx,fill_value=0)
    data=data.join(crashes.groupby(['day','uf']).agg(crashes=('id','size'),serious=('serious','sum'))).fillna(0).reset_index()
    data['observed']=data.day.isin(daily.day.unique())
    data['week']=data.day-pd.to_timedelta(data.day.dt.weekday,unit='D')
    panel=data.groupby(['uf','week']).agg({k:'sum' for k in ['qty','speed','crashes','serious','observed']}).reset_index()
    panel=features(panel)
    valid=panel[panel.observed.eq(7)].dropna()
    signature=hashlib.sha256(pd.util.hash_pandas_object(valid,index=False).values.tobytes() +
                             Path(__file__).read_bytes()).hexdigest()
    checkpoint=dest/('scores-'+signature+'.json')
    previous=json.loads(checkpoint.read_text(encoding='utf8')) if checkpoint.exists() else []
    scores=evaluate(valid,previous,checkpoint)
    monthly=data[data.observed].assign(month=lambda x:x.day.dt.strftime('%Y-%m')).groupby(['month','uf'])[['qty','speed','crashes','serious']].sum().reset_index()
    centered=monthly[['qty','serious']]-monthly.groupby('uf')[['qty','serious']].transform('mean')
    profiles=monthly.groupby('uf')[['qty','speed','crashes','serious']].mean()
    features=StandardScaler().fit_transform(np.log1p(profiles))
    pca=PCA().fit(features)
    clusters=KMeans(n_clusters=3,n_init=10,random_state=42).fit_predict(features)
    anomalies=DBSCAN(eps=1,min_samples=3).fit_predict(features)
    result=dict(audit=audit,files=manifest,missing_dates=dates.difference(daily.day.unique()).strftime('%Y-%m-%d').tolist(),
                monthly=monthly.to_dict('records'),pearson=monthly.qty.corr(monthly.serious),
                spearman=monthly.qty.corr(monthly.serious,method='spearman'),within_uf=centered.qty.corr(centered.serious),
                lagged=valid.lag_qty.corr(valid.serious),pca=pca.explained_variance_ratio_.tolist(),
                clusters={u:int(c) for u,c in zip(profiles.index,clusters)},atypical=profiles.index[anomalies==-1].tolist(),
                scores=scores)
    (dest/'research.json').write_text(json.dumps(result,ensure_ascii=False,allow_nan=False),encoding='utf8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ['root','warehouse','dest']:
        p.add_argument('--'+k,type=Path,required=True)
    run(**vars(p.parse_args()))
