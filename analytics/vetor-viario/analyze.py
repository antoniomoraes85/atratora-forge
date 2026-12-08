from pathlib import Path
import argparse, hashlib, json
import pandas as pd

COLS=['id','pesid','data_inversa','horario','uf','delegacia','classificacao_acidente','estado_fisico','feridos_graves','mortos','causa_principal','causa_acidente']
METRICS=['all','fatal','grave_nonfatal','serious','indeterminate']

def run(root,out):
    out.mkdir(parents=True,exist_ok=True)
    acc=[]; audit=[]
    for p in sorted(root.glob('acidentes*_todas_causas_tipos.csv')):
        d=pd.read_csv(p,sep=';',encoding='latin1',usecols=COLS,dtype=str)
        d['date']=pd.to_datetime(d.data_inversa,errors='coerce')
        d['hour']=pd.to_numeric(d.horario.str[:2],errors='coerce').where(lambda s:s.between(0,23))
        d['fatal']=d.classificacao_acidente.eq('Com Vítimas Fatais')|d.estado_fisico.eq('Óbito')|pd.to_numeric(d.mortos,errors='coerce').gt(0)
        d['grave']=d.estado_fisico.eq('Lesões Graves')|pd.to_numeric(d.feridos_graves,errors='coerce').gt(0)
        d['unknown']=d.estado_fisico.isna()|d.estado_fisico.eq('Não Informado')
        d['cause']=d.causa_acidente.where(d.causa_principal.eq('Sim'))
        g=d[d.id.notna()].groupby('id',sort=False)
        conflicts={c:int(g[c].nunique().gt(1).sum()) for c in ['date','hour','uf','delegacia','classificacao_acidente','cause']}
        a=g.agg(date=('date','first'),hour=('hour','first'),uf=('uf','first'),delegacia=('delegacia','first'),fatal=('fatal','max'),grave=('grave','max'),unknown=('unknown','max'),cause=('cause','first'),classification=('classificacao_acidente','first'))
        for c in ['date','hour','uf','delegacia','cause','classification']:
            raw='classificacao_acidente' if c=='classification' else c
            a.loc[g[raw].nunique().gt(1),c]=None
        with p.open('rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
        audit.append(dict(file=p.name,bytes=p.stat().st_size,sha256=digest,rows=len(d),missing_id=int(d.id.isna().sum()),accidents=len(a),date_min=str(a.date.min()),date_max=str(a.date.max()),conflicts=conflicts))
        acc.append(a.reset_index())
    if not acc: raise SystemExit('Nenhum CSV encontrado')
    a=pd.concat(acc,ignore_index=True)
    if a.id.duplicated().any(): raise ValueError('IDs repetidos entre arquivos: reconciliar antes de agregar')
    a['year']=a.date.dt.year; a['month']=a.date.dt.month; a['weekday']=a.date.dt.dayofweek
    a['serious']=a.fatal|a.grave
    a['grave_nonfatal']=a.grave&~a.fatal
    a['indeterminate']=~a.serious&(a.unknown|a.classification.isna())
    a['all']=1
    rs=a[a.uf.eq('RS')]; local=rs[rs.delegacia.eq('DEL01-RS')]
    tables={}
    for name,frame in [('Brasil',a),('RS',rs),('DEL01-RS',local)]:
        tables[name]=frame[METRICS].sum().astype(int).to_dict()
        frame.groupby(['year','month'])[METRICS].sum().to_csv(out/f'{name}_mensal.csv')
        frame.groupby(['weekday','hour'])[METRICS].sum().to_csv(out/f'{name}_horario.csv')
        frame[frame.serious].groupby('cause').size().sort_values(ascending=False).to_csv(out/f'{name}_causas.csv',header=['serious'])
    ranking=rs.groupby('delegacia')[METRICS].sum().sort_values('all',ascending=False)
    ranking.to_csv(out/'delegacias.csv')
    rs.groupby(['delegacia','year'])[METRICS].sum().to_csv(out/'delegacias_ano.csv')
    rs[rs.month.le(10)].groupby(['delegacia','year'])[METRICS].sum().to_csv(out/'delegacias_jan_out.csv')
    result=dict(audit=audit,scopes=tables,missing_delegacia_rs=int(rs.delegacia.isna().sum()),ranking=ranking.astype(int).to_dict('index'))
    assert int(a.serious.sum())==int(a.fatal.sum()+a.grave_nonfatal.sum())
    (out/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--raw',type=Path,default=Path('data/raw'))
    ap.add_argument('--out',type=Path,default=Path('outputs'))
    args=ap.parse_args(); run(args.raw,args.out)
