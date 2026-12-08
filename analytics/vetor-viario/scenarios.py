"""Reproduce the versioned 2024–Oct/2026 scenario edition.
Local inputs only; output compact aggregates, never row-level records.
"""
from pathlib import Path
import argparse
import hashlib
import json
import unicodedata

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_poisson_deviance

START, END = '2024-01-01', '2026-10-31'
INF_START, INF_END = '2026-01-01', '2026-07-31'
FIXED = ['01-01','04-21','05-01','09-07','10-12','11-02','11-15','11-20','12-25']
EVENTS = {2024:['02-12','02-13','03-29','05-30'],2025:['03-03','03-04','04-18','06-19'],2026:['02-16','02-17','04-03','06-04'],2027:['02-08','02-09','03-26','05-27']}
ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'
INDEX = pd.MultiIndex.from_product([range(5),range(7),range(4)],names=['type','weekday','slot'])
DAY_INDEX = pd.MultiIndex.from_product([range(5),range(7)],names=['type','weekday'])

def daytype(d):
    def direct(x):
        m=x.strftime('%m-%d')
        return 1 if m in FIXED else 2 if m in EVENTS.get(x.year,[]) else 0
    return direct(d) or (3 if direct(d+pd.Timedelta(days=1)) else 4 if direct(d-pd.Timedelta(days=1)) else 0)

def pack(xs):
    out=[]
    for n in xs:
        n=int(n)
        if n<0:
            raise ValueError('Negative count')
        while n>=32:
            out.append(ALPHABET[(n&31)|32])
            n>>=5
        out.append(ALPHABET[n])
    return ''.join(out)

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(4*1024*1024),b''):
            h.update(b)
    return h.hexdigest()

def norm(s):
    return unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()

def find(root, name):
    found=[p for p in root.rglob('*.csv') if norm(p.name)==norm(name)]
    if len(found)!=1:
        raise ValueError('Expected exactly one file: '+name)
    return found[0]

def run(root, dest):
    if dest.exists():
        raise FileExistsError(dest)
    dates=pd.date_range(START,END)
    cal=pd.DataFrame({'date':dates,'weekday':dates.weekday,'type':[daytype(x) for x in dates],'year':dates.year})
    ix=INDEX
    cols=['id','data_inversa','horario','uf','delegacia','mortos','feridos_graves','condicao_metereologica','causa_acidente']
    crash_files=[find(root,f'datatran{y}.csv') for y in [2024,2025,2026]]
    a=pd.concat([pd.read_csv(p,sep=';',encoding='latin1',usecols=cols) for p in crash_files],ignore_index=True)
    if not a.id.is_unique or a.id.isna().any() or a[['mortos','feridos_graves']].isna().any().any():
        raise ValueError('Invalid crash identifiers or severity')
    a['date']=pd.to_datetime(a.data_inversa)
    if a.date.min()!=dates.min() or a.date.max()!=dates.max():
        raise ValueError('Different coverage: review edition before proceeding')
    a['slot']=pd.to_numeric(a.horario.str[:2],errors='raise')//6
    if not a.slot.between(0,3).all():
        raise ValueError('Invalid hour')
    a=a.merge(cal,on='date',validate='many_to_one')
    a['serious']=(a.mortos.gt(0)|a.feridos_graves.gt(0)).astype(int)
    w=a.condicao_metereologica.fillna('Ignorado')
    a['weather']=np.select([w.isin(['Céu Claro','Sol','Nublado']),w.isin(['Chuva','Garoa/Chuvisco']),w.eq('Nevoeiro/Neblina'),w.eq('Ignorado')],[0,1,2,4],default=3)
    c=a.causa_acidente.fillna('').str.lower()
    a['cause']=np.select([c.str.contains('velocidade'),c.str.contains('ultrapassagem'),c.str.contains('álcool'),c.str.contains('reação'),c.str.contains('distância')],[0,1,2,3,4],default=5)
    counts=cal.groupby(['type','weekday']).size().reindex(DAY_INDEX,fill_value=0).tolist()
    res={}; metrics={}; monthly={}; common={}; joint={}
    for name,v in [('Brasil',a),('RS',a[a.uf.eq('RS')]),('DEL01-RS',a[a.uf.eq('RS')&a.delegacia.eq('DEL01-RS')])]:
        m=v.groupby(v.date.dt.to_period('M')).serious.agg(['size','sum']).reindex(pd.period_range(START,END,freq='M'),fill_value=0)
        monthly[name]=pack(m.to_numpy().ravel())
        z=v[v.date.between(INF_START,INF_END)].groupby(['type','weekday','slot']).serious.agg(['size','sum']).reindex(ix,fill_value=0)
        common[name]=z.to_numpy()
        g=v.groupby(['type','weekday','slot'])
        allc=g.size().reindex(ix,fill_value=0)
        ser=g.serious.sum().reindex(ix,fill_value=0)
        q=v[v.serious.eq(1)]
        wt=q.groupby(['type','weekday','slot','weather']).size().unstack(fill_value=0).reindex(index=ix,columns=range(5),fill_value=0)
        ct=q.groupby(['type','weekday','slot','cause']).size().unstack(fill_value=0).reindex(index=ix,columns=range(6),fill_value=0)
        if not ((wt.sum(axis=1)==ser).all() and (ct.sum(axis=1)==ser).all()):
            raise ValueError('Marginals disagree')
        res[name]=pack(np.column_stack([allc,ser,wt,ct]).ravel())
        pairs=[]; last=-1
        for (t,d,h,w,cause),count in q.groupby(['type','weekday','slot','weather','cause']).size().items():
            index=(((t*7+d)*4+h)*5+w)*6+cause
            pairs.extend([index-last-1,int(count)])
            last=index
        joint[name]=pack(pairs)
        panel=cal.merge(pd.DataFrame({'slot':range(4)}),how='cross').merge(v.groupby(['date','slot']).serious.sum().rename('y').reset_index(),how='left',on=['date','slot'])
        panel.y=panel.y.fillna(0)
        train=panel[panel.year.lt(2026)]
        test=panel[panel.year.eq(2026)].copy()
        base=train.groupby(['weekday','slot']).y.mean()
        stats=train.groupby(['type','weekday','slot']).y.agg(['sum','count'])
        pred=[]; baseline=[]
        for row in test.itertuples():
            m=base.loc[(row.weekday,row.slot)]
            s,n=stats.loc[(row.type,row.weekday,row.slot)] if (row.type,row.weekday,row.slot) in stats.index else (0,0)
            baseline.append(m)
            pred.append((s+20*m)/(n+20))
        test['base']=baseline
        test['candidate']=pred
        def score(x,k):
            return [round(mean_absolute_error(x.y,x[k]),6),round(mean_poisson_deviance(x.y,np.maximum(x[k],1e-8)),6)]
        special=test[test.type.ne(0)]
        metrics[name]=dict(n=len(test),events=int(test.y.sum()),base=score(test,'base'),candidate=score(test,'candidate'),specialN=len(special),specialBase=score(special,'base'),specialCandidate=score(special,'candidate'))
        print(name,len(v),int(v.serious.sum()),metrics[name],flush=True)
    cal_i=cal[cal.date.between(INF_START,INF_END)]
    icounts=cal_i.groupby(['type','weekday']).size().reindex(DAY_INDEX,fill_value=0).tolist()
    IC=[]; manifest=[]
    for month in range(1,8):
        p=find(root,f'infracoes2026_{month:02}.csv')
        qty=0; rows=0; seen=set()
        cols=['Data da Infração (DD/MM/AAAA)','UF Infração','Código da Infração','Hora Infração','Qtd Infrações']
        for x in pd.read_csv(p,sep=';',encoding='latin1',usecols=cols,chunksize=250000):
            x=x[cols].copy()
            x.columns=['date','uf','code','hour','qty']
            x['date']=pd.to_datetime(x.date,format='%Y-%m-%d')
            if not (x.hour.between(0,23).all() and x.qty.ge(1).all() and x.date.dt.month.eq(month).all() and x.date.dt.year.eq(2026).all()):
                raise ValueError('Invalid infraction dates/hours/quantities')
            rows+=len(x); qty+=int(x.qty.sum()); seen.update(x.date.unique())
            x['slot']=x.hour//6
            x['speed']=x.qty.where(x.code.isin([74550,74630,74710]),0)
            before=len(x)
            x=x.merge(cal_i[['date','type','weekday']],on='date',validate='many_to_one')
            if len(x)!=before:
                raise ValueError('Calendar join lost records')
            for name,v in [('Brasil',x),('RS',x[x.uf.eq('RS')])]:
                s=v.groupby(['type','weekday','slot'])[['qty','speed']].sum().reset_index()
                s['scope']=name
                IC.append(s)
        if len(seen)!=pd.Period(f'2026-{month:02}',freq='M').days_in_month:
            raise ValueError('Coverage gap: '+p.name)
        manifest.append(dict(file=p.name,sha256=sha(p),rows=rows,quantity=qty))
        print(p.name,rows,qty,flush=True)
    i=pd.concat(IC).groupby(['scope','type','weekday','slot'])[['qty','speed']].sum()
    infra={s:pack(np.column_stack([i.loc[s].reindex(ix,fill_value=0).to_numpy(),common[s]]).ravel()) for s in ['Brasil','RS']}
    result=dict(cutoff=END,counts=counts,infraCounts=icounts,scopes=res,infra=infra,metrics=metrics,monthly=monthly,joint=joint)
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    dest.with_suffix('.manifest.json').write_text(json.dumps(dict(crashes=[dict(file=p.name,sha256=sha(p)) for p in crash_files],infractions=manifest),ensure_ascii=False,indent=2),encoding='utf8')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,required=True)
    p.add_argument('--dest',type=Path,required=True)
    a=p.parse_args()
    run(a.root,a.dest)
