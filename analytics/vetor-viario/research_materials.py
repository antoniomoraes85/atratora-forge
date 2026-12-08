"""Material de pesquisa a partir do painel agregado e dos experimentos."""
import argparse
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from infractions_pilot import REGIONS


def render(source, assets, summary):
    data=json.loads(source.read_text(encoding='utf8'))
    assets.mkdir(parents=True,exist_ok=True)
    monthly=pd.DataFrame(data['monthly'])
    monthly['region']=monthly.uf.map({u:r for r,states in REGIONS.items() for u in states})
    scores=pd.DataFrame(data['scores'])
    scores.to_csv(assets/'modelos.csv',index=False)
    avg=scores[scores.group.isin(['base','D'])].groupby(['target','south','model'],as_index=False).mae.mean()
    summary.write_text(json.dumps(dict(monthly=monthly.to_dict('records'),models=avg.to_dict('records')),ensure_ascii=False,separators=(',',':')),encoding='utf8')
    for area in ['Brasil','RS']:
        m=monthly if area=='Brasil' else monthly[monthly.uf==area]
        series=m.groupby('month').qty.sum()
        index=pd.period_range(series.index.min(),series.index.max(),freq='M').astype(str)
        fig=plt.figure(figsize=(10.8,13.5),dpi=100,facecolor='#f6f3ed')
        fig.text(.09,.92,'ATRATOR   /   VETOR VIÁRIO',color='#795426',fontsize=18)
        fig.text(.09,.84,'Infrações registradas',fontsize=38,weight='bold')
        fig.text(.09,.79,area+'  ·  jan/2024 a jul/2026',fontsize=20)
        ax=fig.add_axes([.13,.36,.78,.35])
        ax.plot(range(len(index)),series.reindex(index)/1000,color='#365c69',marker='.')
        ax.set_xticks(range(0,len(index),6),index[::6],rotation=20)
        ax.set_ylabel('Milhares de infrações')
        ax.spines[['top','right']].set_visible(False)
        fig.text(.09,.22,'Junho de 2024 sem arquivo local.',fontsize=19)
        fig.text(.09,.16,'Fonte: Dados Abertos da PRF. Edição em auditoria.',fontsize=14)
        fig.text(.09,.12,'Análise independente. Contagens dependem da fiscalização.',fontsize=14)
        for ext in ['svg','png']:
            fig.savefig(assets/f'folder-{area}.{ext}')
        plt.close(fig)
    audit={k:v for k,v in data.items() if k not in ['scores','monthly']}
    audit['totals']=monthly.groupby(monthly.month.str[:4]).qty.sum().astype(int).to_dict()
    national=monthly[monthly.month.str.startswith('2025')].groupby('month')[['qty','crashes','serious']].sum()
    tax=pd.read_csv(source.parent/'taxonomia-v1.csv').groupby('category').quantity.sum().sort_values(ascending=False)
    report=['# Boletim técnico de inteligência viária','',
            'Fonte: PRF. Cobertura local de janeiro de 2024 a julho de 2026, com lacuna em junho de 2024.',
            f"Linhas válidas de infrações: {data['audit']['rows']:,}. Ato repetido ou sem identificação: {data['audit']['repeated_or_missing']}.",
            '', '## Composição das autuações', '',
            '| Categoria descritiva | Quantidade | Participação |','|---|---:|---:|']
    for category,qty in tax.items():
        report.append(f'| {category} | {qty} | {qty/tax.sum():.1%} |')
    report+=['','## Variação mensal em 2025','',
             'O ano completo permite comparar meses. A série curta impede atribuir a diferença a uma sazonalidade estável.',
             '', '| Mês | Infrações | Sinistros | Graves ou fatais |','|---|---:|---:|---:|']
    for month,row in national.iterrows():
        report.append(f'| {month} | {row.qty} | {row.crashes} | {row.serious} |')
    report+=['','## Validação retrospectiva','',
             'MAE médio das três janelas temporais. As referências e os candidatos com todas as variáveis aparecem abaixo.',
             '', '| Desfecho | Modelo | Sul fora do treino | MAE |','|---|---|---|---:|']
    for row in avg.itertuples():
        report.append(f"| {row.target} | {row.model} | {'sim' if row.south else 'não'} | {row.mae:.3f} |")
    report+=['','## Limitações','',
             'Registros absolutos dependem da fiscalização e da exposição ao tráfego. A atribuição das infrações à DEL01-RS requer circunscrição oficial vigente.',
             'O experimento usa datas de ocorrência. A disponibilidade das revisões na data da previsão permanece desconhecida.']
    (assets/'boletim.md').write_text('\n'.join(report)+'\n',encoding='utf8')
    (assets/'auditoria.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False),encoding='utf8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ['source','assets','summary']:
        p.add_argument('--'+k,type=Path,required=True)
    render(**vars(p.parse_args()))
