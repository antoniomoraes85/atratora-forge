"""Consultas locais de cobertura, perfis por estado e calibração retrospectiva."""
import json
from pathlib import Path
import duckdb
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from research import features

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'analytics/vetor-viario/outputs'
W=OUT/'warehouse'
P=ROOT/'public/vetor-viario/pesquisa'
def run():
    db=duckdb.connect()
    m=json.loads((W/'manifest.json').read_text(encoding='utf8'))
    db.read_parquet([str(next(W.glob('*/'+x['sha256']+'.parquet'))) for x in m]).create_view('tickets')
    crashes=pd.concat([pd.read_csv(p,sep=';',encoding='latin1',usecols=['data_inversa','horario','uf','mortos','feridos_graves','causa_acidente'])
                       for p in (ROOT/'ACIDENTES').glob('datatran*.csv')])
    crashes['day']=pd.to_datetime(crashes.data_inversa)
    crashes['hour']=crashes.horario.str[:2].astype(int)
    crashes['serious']=crashes.mortos.gt(0)|crashes.feridos_graves.gt(0)
    db.register('crashes',crashes)
    db.sql("""with i as (select uf,day,hour,sum(qty) as qty from tickets group by all),
     s as (select uf,day,hour,count(*) crashes,sum(serious::int) serious from crashes group by all)
     select * from i full join s using(uf,day,hour)""").to_parquet(str(OUT/'research/uf-dia-hora.parquet'))
    annual=db.sql("""select uf,year(day) ano,sum(qty) total,sum(case when code in ('74550','74630','74710') then qty else 0 end) velocidade
     from tickets group by all""").df()
    days=db.sql('select distinct day from tickets').df().iloc[:,0]
    observed=crashes[crashes.day.isin(days)]
    causes=observed.groupby(['uf',observed.day.dt.year.rename('ano'),'causa_acidente']).size().rename('n').reset_index()
    annual.merge(causes.sort_values('n',ascending=False).drop_duplicates(['uf','ano']),on=['uf','ano']).to_csv(P/'perfis-uf.csv',index=False)
    daily=db.sql("select uf,day,sum(qty) qty,sum(case when code in ('74550','74630','74710') then qty else 0 end) speed from tickets group by all").df()
    ix=pd.MultiIndex.from_product([sorted(annual.uf.unique()),pd.date_range(days.min(),days.max())],names=['uf','day'])
    d=daily.set_index(['uf','day']).reindex(ix,fill_value=0).join(observed.groupby(['uf','day']).agg(crashes=('hour','size'),serious=('serious','sum'))).fillna(0).reset_index()
    d['observed']=d.day.isin(days)
    d['week']=d.day-pd.to_timedelta(d.day.dt.weekday,unit='D')
    weeks=d.groupby(['uf','week'])[['qty','speed','crashes','serious','observed']].sum().reset_index()
    # Sinistros seguem observados em junho/24, ainda que faltem autuações.
    totals=crashes.assign(week=crashes.day-pd.to_timedelta(crashes.day.dt.weekday,unit='D')).groupby(['uf','week']).agg(crashes=('hour','size'),serious=('serious','sum'))
    weeks=weeks.drop(columns=['serious','crashes']).join(totals,on=['uf','week']).fillna(0)
    weeks=features(weeks).dropna()
    weeks=weeks[weeks.observed.eq(7)]
    cal=[]
    for target in ['crashes','serious']:
        cols=[target+'_prev',target+'_avg','lag_qty','lag_speed','sin','cos']
        for lo,hi in [('2025-04-07','2025-07-07'),('2025-10-06','2026-01-05'),('2026-03-02','2026-06-01')]:
            tr=weeks[weeks.week.lt(lo)]
            te=weeks[weeks.week.ge(lo)&weeks.week.lt(hi)].copy()
            model=HistGradientBoostingRegressor(loss='poisson',max_iter=60,max_leaf_nodes=10,random_state=42).fit(tr[cols],tr[target])
            te['pred']=model.predict(te[cols])
            te['bin']=pd.qcut(te.pred,5,labels=False,duplicates='drop')
            cal.extend(te.groupby('bin').agg(expected=('pred','mean'),observed=(target,'mean'),n=(target,'size')).reset_index().assign(fold=lo,target=target).to_dict('records'))
    pd.DataFrame(cal).to_csv(P/'calibracao-contagens.csv',index=False)

if __name__=='__main__':
    run()
