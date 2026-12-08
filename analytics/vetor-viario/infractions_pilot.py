"""Reproduce the Jan-Jul 2026 pilot; no raw records or identifiers in output."""
import argparse, hashlib, json, re, unicodedata
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import PoissonRegressor
from sklearn.metrics import mean_absolute_error, mean_poisson_deviance

UF='UF Infração'; DATE='Data da Infração (DD/MM/AAAA)'; CODE='Código da Infração'; DESC='Descrição Abreviada Infração'; Q='Qtd Infrações'; ID='Número do Auto'
SPEED={'74550','74630','74710'}
STATES='AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO'.split()
REGIONS={r:s.split() for r,s in {'Norte':'AC AP AM PA RO RR TO','Nordeste':'AL BA CE MA PB PE PI RN SE','Centro-Oeste':'DF GO MT MS','Sudeste':'ES MG RJ SP','Sul':'PR RS SC'}.items()}
MONTHS=[f'2026-{i:02}' for i in range(1,8)]
def find_inputs(root):
    paths={}
    for p in root.rglob('*.csv'):
        name=unicodedata.normalize('NFKD',p.name).encode('ascii','ignore').decode().lower()
        m=re.fullmatch(r'infracoes(20\d{2})_(\d{2})\.csv',name)
        if not m: continue
        k='-'.join(m.groups())
        if k not in MONTHS: continue
        if k in paths: raise ValueError('Arquivos concorrentes para '+k)
        paths[k]=p
    if sorted(paths)!=MONTHS: raise ValueError('Cobertura piloto incompleta')
    return paths

def run(root,dest):
    paths=find_inputs(root)
    agg=[]; weekly=[]; audit=[]; ids=[]
    for month in MONTHS:
        p=paths[month]; h=hashlib.sha256()
        with p.open('rb') as f:
            for b in iter(lambda:f.read(4194304),b''): h.update(b)
        count=qty=invalid=missing=badq=0; dates_seen=set()
        for d in pd.read_csv(p,sep=';',encoding='latin1',usecols=[ID,DATE,UF,CODE,DESC,Q],dtype=str,chunksize=250000):
            count+=len(d)
            if d[ID].isna().any(): raise ValueError('Identificador ausente')
            q=pd.to_numeric(d[Q],errors='coerce'); goodq=q.notna()&q.ge(0)&q.mod(1).eq(0); badq+=int((~goodq).sum())
            d['q']=q.where(goodq,0).astype('int64'); qty+=int(d.q.sum())
            dt=pd.to_datetime(d[DATE],format='%Y-%m-%d',errors='coerce'); good=dt.notna()&dt.dt.strftime('%Y-%m').eq(month)
            invalid+=int((~good).sum()); missing+=int((~d[UF].isin(STATES)).sum())
            ids.append(pd.util.hash_pandas_object(d[ID],index=False).to_numpy())
            d=d.loc[good&goodq].copy(); dt=dt.loc[d.index]; dates_seen.update(dt.dt.strftime('%Y-%m-%d').unique())
            d['uf']=d[UF].where(d[UF].isin(STATES),'Não informado'); d['code']=d[CODE].fillna('Não informado'); d['desc']=d[DESC].fillna('Não informado')
            d['speed']=d.code.isin(SPEED); d['week']=dt.dt.to_period('W-SUN').dt.start_time; d['month']=month
            agg.append(d.groupby(['month','uf','code','desc']).q.sum()); weekly.append(d.groupby(['week','uf','speed']).q.sum())
        expected=pd.Period(month,freq='M').days_in_month
        audit.append(dict(month=month,file=p.name,sha256=h.hexdigest(),rows=count,quantity=qty,invalid_date=invalid,invalid_quantity=badq,invalid_uf=missing,days=len(dates_seen),min_date=min(dates_seen),max_date=max(dates_seen)))
        if invalid or badq or missing or len(dates_seen)!=expected: raise ValueError('Inconsistência no mês '+month)
        print(month,count,flush=True)
    allids=np.concatenate(ids); duplicate=int(len(allids)-len(np.unique(allids))); del ids,allids
    if duplicate: raise ValueError('Hashes de auto repetidos; verificar grão antes de continuar')
    a=pd.concat(agg).groupby(level=[0,1,2,3]).sum().reset_index()
    w=pd.concat(weekly).groupby(level=[0,1,2]).sum().unstack(fill_value=0).rename(columns={False:'other',True:'speed'}).reset_index()
    c=pd.concat([pd.read_csv(root/f'datatran{y}.csv',sep=';',encoding='latin1',usecols=['id','data_inversa','uf','mortos','feridos_graves']) for y in [2024,2025,2026]],ignore_index=True)
    if not c.id.is_unique: raise ValueError('IDs de sinistros duplicados')
    c['date']=pd.to_datetime(c.data_inversa); c['serious']=(c.mortos.gt(0)|c.feridos_graves.gt(0)).astype(int); c['week']=c.date.dt.to_period('W-SUN').dt.start_time
    cc=c[c.date.between('2026-01-01','2026-07-31')]
    def summarize(d,cr):
        codes=d.groupby('code').q.sum().sort_values(ascending=False).head(5); top=[]
        for k,v in codes.items(): top.append(dict(code=k,description=d[d.code.eq(k)].groupby('desc').q.sum().idxmax(),count=int(v)))
        return dict(infractions=int(d.q.sum()),speed=int(d.loc[d.code.isin(SPEED),'q'].sum()),crashes=len(cr),serious=int(cr.serious.sum()),top=top,monthly=[int(d.loc[d.month.eq(m),'q'].sum()) for m in MONTHS])
    scopes={'Brasil':summarize(a,cc)}
    for uf in STATES: scopes[uf]=summarize(a[a.uf.eq(uf)],cc[cc.uf.eq(uf)])
    for reg,ufs in REGIONS.items(): scopes[reg]=summarize(a[a.uf.isin(ufs)],cc[cc.uf.isin(ufs)])
    for k in ['infractions','speed','crashes','serious']:
        if sum(scopes[u][k] for u in STATES)!=scopes['Brasil'][k]: raise ValueError('Totais por UF divergentes')
    v=[scopes[u] for u in STATES]
    corr={k:float(spearmanr([x[k] for x in v],[x['serious'] for x in v]).statistic) for k in ['infractions','speed']}
    weeks=pd.date_range('2026-01-05','2026-07-20',freq='W-MON'); ix=pd.MultiIndex.from_product([weeks,STATES],names=['week','uf'])
    panel=w.set_index(['week','uf'])[['speed','other']].reindex(ix,fill_value=0).reset_index()
    panel['y']=cc.groupby(['week','uf']).serious.sum().reindex(ix,fill_value=0).to_numpy()
    panel=panel.sort_values(['uf','week'])
    for k in ['speed','other']: panel['lag_'+k]=np.log1p(panel.groupby('uf')[k].shift(1))
    hist=c[c.date.lt('2026-01-01')].groupby('uf').serious.sum()/((pd.Timestamp('2026-01-01')-pd.Timestamp('2024-01-01')).days/7)
    panel['hist']=np.log1p(panel.uf.map(hist)); panel=panel.dropna()
    train=panel.week.lt('2026-05-04'); valid=panel.week.ge('2026-05-04')&panel.week.lt('2026-06-01'); test=panel.week.ge('2026-06-01')
    def metrics(y,p): return dict(mae=float(mean_absolute_error(y,p)),deviance=float(mean_poisson_deviance(y,np.maximum(p,1e-6))))
    results={}
    for name,cols in [('history',['hist']),('history_plus_infractions',['hist','lag_speed','lag_other'])]:
        candidates=[]
        for alpha in [.01,.1,1.]:
            model=make_pipeline(StandardScaler(),PoissonRegressor(alpha=alpha,max_iter=500)); model.fit(panel.loc[train,cols],panel.loc[train,'y'])
            m=metrics(panel.loc[valid,'y'],model.predict(panel.loc[valid,cols])); candidates.append((m['deviance'],alpha,m))
        _,alpha,vm=min(candidates,key=lambda x:x[0])
        model=make_pipeline(StandardScaler(),PoissonRegressor(alpha=alpha,max_iter=500)); model.fit(panel.loc[train|valid,cols],panel.loc[train|valid,'y'])
        results[name]=dict(alpha=alpha,validation=vm,test=metrics(panel.loc[test,'y'],model.predict(panel.loc[test,cols])))
    baseline=metrics(panel.loc[test,'y'],np.expm1(panel.loc[test,'hist']))
    out=dict(period='2026-01-01 a 2026-07-31',source_status='Arquivos fornecidos pelo usuário; hashes locais conferidos, equivalência com download oficial ainda pendente.',audit=audit,duplicate_hashes=duplicate,months=MONTHS,scopes=scopes,correlation=corr,experiment=dict(grain='UF × semana completa',train=int(train.sum()),validation=int(valid.sum()),test=int(test.sum()),test_events=int(panel.loc[test,'y'].sum()),baseline=baseline,models=results,availability='Datas de publicação por registro não disponíveis: experimento retrospectivo, não comprova desempenho em tempo real.'))
    official = Path(__file__).resolve().parents[2] / 'public/vetor-viario/pesquisa/fontes.json'
    if official.exists():
        verified = {m['sha256'] for r in json.loads(official.read_text(encoding='utf8'))['archives'] for m in r['members']}
        if all(a['sha256'] in verified for a in audit):
            out['source_status'] = 'Os sete CSVs do piloto coincidem por SHA-256 com os membros do arquivo oficial da PRF.'
    dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists(): raise FileExistsError(dest)
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,required=True); p.add_argument('--dest',type=Path,required=True)
    a=p.parse_args(); run(a.root,a.dest)
