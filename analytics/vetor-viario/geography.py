"""Agregados locais para revisão geográfica e taxonomia descritiva v1."""
import argparse
from pathlib import Path
import duckdb
import pandas as pd

RULES = [
    ('velocidade','74550 74630 74710','218','velocidade'),
    ('ultrapassagem','59670 59080','20','ultrapassar'),
    ('álcool','51691','165','álcool'),
    ('cinto','51851 51852','167','cinto'),
    ('capacete','76842','244','capacete'),
    ('distração','76331 76332 73662','252','celular'),
    ('documentação','65992','230','licenciado'),
    ('conservação','67261','230','conservação'),
    ('cargas','68311 68312 68313','231','excesso de peso')
]


def export(root, warehouse, dest):
    dest.mkdir(parents=True,exist_ok=True)
    db=duckdb.connect()
    import json
    manifest=json.loads((warehouse/'manifest.json').read_text(encoding='utf8'))
    db.read_parquet([str(next(warehouse.glob('*/'+r['sha256']+'.parquet'))) for r in manifest]).create_view('records')
    codes=db.sql('select code,legal,description,sum(qty)::bigint as quantity from records group by all').df()
    codes['category']='não classificado'
    for category,keys,article,word in RULES:
        match=(codes.code.isin(keys.split()) & codes.legal.str.extract(r'(\d+)',expand=False).str.startswith(article,na=False)
               & codes.description.str.contains(word,case=False,regex=False,na=False))
        codes.loc[match,'category']=category
    codes.to_csv(dest/'taxonomia-v1.csv',index=False)
    c=pd.concat([pd.read_csv(p,sep=';',encoding='latin1',usecols=['data_inversa','uf','br','km','municipio','mortos','feridos_graves','causa_acidente'])
                 for p in root.glob('datatran*.csv')])
    c['km']=pd.to_numeric(c.km.astype(str).str.replace(',','.'),errors='coerce')
    c['serious']=c.mortos.gt(0)|c.feridos_graves.gt(0)
    db.register('crashes',c)
    for name,infkey,crashkey in [('municipio','strip_accents(upper(trim(city)))','strip_accents(upper(trim(municipio)))'),
                                 ('br50km','concat(br,\':\',floor(km/50))','concat(cast(br as int),\':\',floor(km/50))')]:
        where=' where br is not null and km>=0' if name=='br50km' else ''
        query=f"""with i as (select uf, {infkey} as unit,date_trunc('month',day) as month,sum(qty) as infractions
            from records {where} group by all), s as (select uf,{crashkey} as unit,date_trunc('month',cast(data_inversa as date)) as month,
            count(*) as crashes,sum(serious::integer) as serious from crashes {where} group by all)
            select * from i full join s using(uf,unit,month)"""
        db.sql(query).to_parquet(str(dest/(name+'.parquet')))
    c.groupby(['uf','causa_acidente']).size().rename('crashes').to_csv(dest/'causas-uf.csv')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ['root','warehouse','dest']:
        p.add_argument('--'+k,type=Path,required=True)
    export(**vars(p.parse_args()))
