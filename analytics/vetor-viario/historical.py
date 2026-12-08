"""Agregados por ocorrência para a interface e os materiais. Nenhum microdado exportado."""
import argparse,json
from pathlib import Path
import pandas as pd

def run(raw,out):
    cols=['id','data_inversa','horario','uf','delegacia','mortos','feridos_graves','causa_acidente']
    d=pd.concat([pd.read_csv(p,sep=';',encoding='latin1',usecols=cols) for p in sorted(raw.glob('datatran*.csv'))],ignore_index=True)
    assert d.id.is_unique and not d.id.isna().any()
    d['day']=pd.to_datetime(d.data_inversa,errors='raise').dt.weekday
    d['hour']=pd.to_numeric(d.horario.str[:2],errors='raise')
    assert d.hour.between(0,23).all()
    d['slot']=d.hour//6
    d['serious']=d.mortos.gt(0)|d.feridos_graves.gt(0)
    rs=d[d.uf.eq('RS')]
    ix=pd.MultiIndex.from_product([range(7),range(4)],names=['day','slot'])
    result={}
    for k,v in [('Brasil',d),('RS',rs),('DEL01-RS',rs[rs.delegacia.eq('DEL01-RS')])]:
        s=v[v.serious]
        result[k]=dict(all=len(v),serious=len(s),fatal=int(v.mortos.gt(0).sum()),deaths=int(v.mortos.sum()),severe_injuries=int(v.feridos_graves.sum()),weekly=s.groupby(['day','slot']).size().reindex(ix,fill_value=0).tolist(),causes={str(k):int(v) for k,v in s.causa_acidente.value_counts().head(5).items()},peak_day=int(s.day.value_counts().idxmax()),peak_hour=int(s.hour.value_counts().idxmax()))
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--raw',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();run(a.raw,a.out)
