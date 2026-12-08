"""Gera a coleção de divulgação exclusivamente com resultados agregados auditados."""
import json
from pathlib import Path
import textwrap
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[2]
DATA=ROOT/'src/modules/vetor-viario/data'
PUBLIC=ROOT/'public/vetor-viario/pesquisa'
def read(p):
    return json.loads(p.read_text(encoding='utf8'))

def generate():
    e=read(DATA/'edition.json')
    lab=read(DATA/'research-summary.json')
    monthly=pd.DataFrame(lab['monthly'])
    yr=monthly[monthly.month.str.startswith('2025')]
    audit=read(PUBLIC/'auditoria.json')
    sim=pd.DataFrame(read(DATA/'sim-seeds.json'))
    score=pd.DataFrame(lab['models'])
    rank=e['ranking']
    tax=pd.read_csv(ROOT/'analytics/vetor-viario/outputs/research/taxonomia-v1.csv')
    top=tax.groupby('category').quantity.sum().drop('não classificado').nlargest(4).to_dict()
    values=lambda area:{'Todos':e['scopes'][area]['all'],'Graves ou fatais':e['scopes'][area]['serious'],'Fatais':e['scopes'][area]['fatal']}
    sheets=[
        ('nacional','Sinistros no Brasil',values('Brasil'),'Ocorrências distintas por gravidade. As categorias se sobrepõem.','jan/2024–out/2026'),
        ('regioes','Infrações por região',yr.groupby('region').qty.sum().sort_values(ascending=False).to_dict(),'Soma de autuações por região. A exposição ao tráfego varia.','2025'),
        ('delegacias','Demanda registrada no RS',dict(sorted(((k,v['all']) for k,v in rank.items()),key=lambda x:-x[1])[:5]),'Cinco delegacias com mais registros de sinistros. Contagens não medem horas de trabalho.','jan/2024–out/2026'),
        ('del01','Sinistros na DEL01-RS',values('DEL01-RS'),'Recorte pela delegacia do sinistro. As infrações não foram atribuídas à circunscrição.','jan/2024–out/2026'),
        ('condutas','Infrações predominantes',top,'Quatro categorias classificadas com maior volume. Taxonomia parcial por código, enquadramento e descrição.','jan/2024–jul/2026'),
        ('tempo','Meses com mais sinistros no RS',yr[yr.uf.eq('RS')].groupby('month').crashes.sum().nlargest(4).to_dict(),'Meses de 2025 ordenados pelo volume observado. Um ano é insuficiente para estabelecer sazonalidade.','2025'),
        ('associacao','Infrações e sinistros graves',{'Pearson':audit['pearson'],'Spearman':audit['spearman'],'Pearson dentro da UF':audit['within_uf']},'Correlações por UF e mês. Centralizar pela UF reduz a associação. Não há identificação causal.','jan/2024–jul/2026'),
        ('modelos','Erro por UF e semana',score[(~score.south)&score.target.eq('serious')].nsmallest(5,'mae').set_index('model').mae.to_dict(),'Cinco menores MAEs entre referências e modelos completos. Média de três janelas retrospectivas.','validação 2025–2026'),
        ('plataforma','Cobertura do laboratório',{'UFs':monthly.uf.nunique(),'Meses com infrações':monthly.month.nunique(),'CSVs de infrações':len(audit['files'])},'Inventário de unidades, períodos e arquivos. Junho de 2024 está ausente.','jan/2024–jul/2026'),
        ('simulacao','Prevenção em simulação',sim[sim.effect.eq(.2)].set_index('policy')['mean'].to_dict(),'Custo em unidades sintéticas. Efeito hipotético de 0,20 e três sementes. Não estima impacto real.','horizonte sintético de 8 semanas')]
    output=PUBLIC/'colecao'
    output.mkdir(exist_ok=True)
    index=[]
    for slug,title,series,note,period in sheets:
        for fmt,h in [('feed',13.5),('story',19.2)]:
            fig=plt.figure(figsize=(10.8,h),dpi=100,facecolor='#f9f6ee')
            fig.text(.08,.91,'ATRATOR    /    VETOR VIÁRIO',fontsize=19,color='#8c602c',weight='bold')
            fig.text(.08,.81,title,fontsize=28,color='#173440',weight='bold')
            fig.text(.08,.76,period,fontsize=18,color='#465a63')
            ax=fig.add_axes([.29,.34,.54,.33])
            bars=ax.barh(list(series),list(series.values()),color=['#976a35']+['#3f6170']*(len(series)-1))
            ax.invert_yaxis()
            ax.set_axisbelow(True)
            ax.spines[:].set_visible(False)
            ax.xaxis.set_visible(False)
            ax.set_facecolor('#f9f6ee')
            for bar,value in zip(bars,series.values()):
                label=(f'{value:,}'.replace(',','.') if float(value).is_integer() else f'{value:.3f}'.replace('.',','))
                ax.text(bar.get_width(),bar.get_y()+bar.get_height()/2,'  '+label,va='center',fontsize=13)
            fig.text(.08,.23,textwrap.fill(note,60),fontsize=15,color='#173440',va='top')
            source='Simulador sintético ATRATOR' if slug=='simulacao' else 'PRF · Dados Abertos e cálculos ATRATOR'
            fig.text(.08,.09,source+'\nAnálise independente',fontsize=13,color='#465a63')
            for ext in ['png','svg']:
                fig.savefig(output/f'{slug}-{fmt}.{ext}')
            plt.close(fig)
        index.append(dict(slug=slug,title=title))
    (DATA/'folder-index.json').write_text(json.dumps(index,ensure_ascii=False),encoding='utf8')

if __name__=='__main__':
    generate()
