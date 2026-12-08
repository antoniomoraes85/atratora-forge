"""Treino reproduzível e teste temporal; Python 3.11+.
Executar: python predict.py --raw data/raw --out ../../src/modules/vetor-viario/data/predictor.json
Revisar a edição antes de publicar; não versionar microdados.
"""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
import pandas as pd

ALPHAS=(0,1,4,16,64,256,1024)
def panel(d,lo,hi):
    dates=pd.date_range(lo,hi,freq='D')
    ix=pd.MultiIndex.from_product([dates,range(4)],names=['date','slot'])
    return d[d.date.between(lo,hi)&d.serious].groupby(['date','slot']).size().reindex(ix,fill_value=0).reset_index(name='y').assign(day=lambda x:x.date.dt.weekday)
def fit(p,alpha):
    g=p.groupby(['day','slot']).y.agg(['sum','count'])
    return ((g['sum']+alpha*p.y.mean())/(g['count']+alpha)).to_numpy()
def pred(p,r): return r[(p.day*4+p.slot).to_numpy()]
def score(p,v):
    y=p.y.to_numpy()
    return {'mae':float(np.abs(y-v).mean()),'rmse':float(np.sqrt(np.mean((y-v)**2))),'mean_poisson_deviance':float(2*np.mean(np.where(y>0,y*np.log(np.maximum(y,1)/np.maximum(v,1e-12)),0)-y+v))}
def run(raw,out):
    files=sorted(raw.glob('datatran*.csv'))
    if [f.stem for f in files]!=['datatran2024','datatran2025','datatran2026']: raise ValueError('Edição atual exige exatamente datatran 2024–2026; revise o protocolo para novas edições.')
    ds=[]; sources=[]
    for f in files:
        d=pd.read_csv(f,sep=';',encoding='latin1',dtype={'id':str},low_memory=False)
        assert not d.id.isna().any() and d.id.is_unique
        d['date']=pd.to_datetime(d.data_inversa,errors='raise')
        d['slot']=pd.to_numeric(d.horario.str[:2],errors='coerce')//6
        assert d.slot.isin(range(4)).all()
        assert d[['mortos','feridos_graves']].notna().all().all()
        d['serious']=d.mortos.gt(0)|d.feridos_graves.gt(0)
        ds.append(d)
        with f.open('rb') as stream: sha=hashlib.file_digest(stream,'sha256').hexdigest()
        sources.append({'name':f.name,'sha256':sha,'rows':len(d)})
    a=pd.concat(ds,ignore_index=True); assert a.id.is_unique
    cutoff=str(a.date.max().date()); assert '2026-01-01'<=cutoff<='2026-12-31'
    rs=a[a.uf.eq('RS')]
    scopes={'Brasil':a,'RS':rs,**{k:v for k,v in rs.groupby('delegacia') if str(k).startswith('DEL')}}
    result={'schema_version':1,'cutoff':cutoff,'start':'2024-01-01','target':'Sinistros com mortos > 0 ou feridos_graves > 0','method':'Média regularizada por dia da semana e janela de 6h; treino 2024, ajuste 2025, teste 2026, reajuste final.','sources':sources,'source_status':'Arquivos fornecidos; equivalência com downloads oficiais pendente.','models':{}}
    manifest = Path(__file__).resolve().parents[2] / 'docs/vetor-viario/fontes-2026-10.json'
    verified = {row['file']: row['official_sha256'] for row in json.loads(manifest.read_text(encoding='utf-8'))['files']}
    if all(verified.get(row['name']) == row['sha256'] for row in sources):
        result['source_status'] = 'Os três CSVs datatran coincidem por SHA-256 com os downloads oficiais da PRF.'
    for name,d in scopes.items():
        tr=panel(d,'2024-01-01','2024-12-31'); va=panel(d,'2025-01-01','2025-12-31')
        tv=pd.concat([tr,va]); te=panel(d,'2026-01-01',cutoff)
        alpha=min(ALPHAS,key=lambda z:score(va,pred(va,fit(tr,z)))['mean_poisson_deviance'])
        model=score(te,pred(te,fit(tv,alpha))); base=score(te,np.full(len(te),tv.y.mean()))
        final=fit(pd.concat([tv,te]),alpha)
        result['models'][name]={'alpha':alpha,'test_windows':len(te),'test_events':int(te.y.sum()),'model':{k:round(v,6) for k,v in model.items()},'baseline':{k:round(v,6) for k,v in base.items()},'rates':[round(float(x),6) for x in final]}
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--raw',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();run(a.raw,a.out)
