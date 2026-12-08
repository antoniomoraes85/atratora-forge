import { useState } from 'react';
import lab from './data/research-summary.json';

type Props = { scope: string };
const format = (n:number) => n.toLocaleString('pt-BR');

export function ResearchPanel({scope}:Props) {
  const [year, setYear] = useState('2025');
  const [target, setTarget] = useState('serious');
  const rows = lab.monthly.filter(r => r.month.startsWith(year) &&
    (scope === 'Brasil' || r.uf === scope || r.region === scope));
  const months = [...new Set(rows.map(r=>r.month))].sort();
  const scores = lab.models.filter(r=>r.target === target && !r.south);
  return <section aria-label="Pesquisa longitudinal">
    <h3>Série histórica · {scope}</h3>
    <label className="vv-field">Ano da série<select value={year} onChange={e=>setYear(e.target.value)}>
      {['2024','2025','2026'].map(y=><option key={y}>{y}</option>)}</select></label>
    <p>Meses com registros locais. Uma lacuna indica cobertura ausente. As contagens dependem da fiscalização e do volume de tráfego.</p>
    <div className="vv-heat-scroll"><table className="vv-heat"><caption>Infrações e sinistros por mês</caption>
      <thead><tr><th>Mês</th><th>Infrações</th><th>Sinistros</th><th>Graves ou fatais</th></tr></thead>
      <tbody>{months.map(month=>{
        const period=rows.filter(r=>r.month===month);
        return <tr key={month}><th scope="row">{month}</th>{(['qty','crashes','serious'] as const).map(k=>
          <td key={k}>{format(period.reduce((sum,r)=>sum+r[k],0))}</td>)}</tr>;
      })}</tbody></table></div>
    <details><summary>Como interpretar a associação</summary>
      <p>Nas contagens mensais por UF, Pearson foi 0,623 e Spearman 0,882. Após descontar a média de cada UF, Pearson caiu para 0,070. A diferença de escala entre estados explica parte importante da associação observada.</p>
      <p>Os 31 CSVs coincidem por SHA-256 com os arquivos da PRF. Junho de 2024 está ausente. Para 2025, o Anuário registra 89 infrações a mais que a base local. As datas de disponibilidade dos registros são desconhecidas.</p>
    </details>
    <h3>Avaliação retrospectiva por UF e semana</h3>
    <label className="vv-field">Desfecho<select value={target} onChange={e=>setTarget(e.target.value)}>
      <option value="serious">Graves ou fatais</option><option value="crashes">Todos os sinistros</option>
    </select></label><p>MAE médio em três períodos de validação. Cada modelo usa histórico, infrações defasadas e calendário, salvo as referências históricas.</p>
    <div className="vv-causes">{scores.map(r=><div key={r.model}><div><span>{r.model}</span><b>{format(r.mae)}</b></div></div>)}</div>
    <p>Resultados exploratórios. O teste prospectivo depende de uma edição futura.</p>
    <a download href={import.meta.env.BASE_URL+'vetor-viario/pesquisa/modelos.csv'}>Baixar resultados por período e ablação (CSV)</a>
        <details><summary>Simulação de prevenção</summary><p>Em um cenário sintético de oito semanas com orçamento para três ações educativas, o MPC teve custo médio de 17,49 quando o efeito hipotético foi 0,20. Com efeito zero, tanto o MPC quanto a estratégia inativa tiveram custo 20,62. Esses valores estão em unidades de custo simulado.</p>
      <a download href={import.meta.env.BASE_URL+'vetor-viario/pesquisa/simulacao.json'}>Comparar as cinco estratégias (JSON)</a></details>
    <h3>Divulgação da série histórica</h3>
    <p><a download href={import.meta.env.BASE_URL+'vetor-viario/pesquisa/boletim.md'}>Baixar boletim técnico</a> · <a href={import.meta.env.BASE_URL+'vetor-viario/pesquisa/fontes.json'}>Conferir fontes oficiais e hashes</a></p>
    <div className="vv-material-grid">{['Brasil','RS'].map(area=><article key={area}>
      <img loading="lazy" style={{width:'100%',height:'auto'}} src={import.meta.env.BASE_URL+'vetor-viario/pesquisa/folder-'+area+'.svg'} alt={'Série mensal de infrações · '+area}/>
      <div>{['png','svg'].map(ext=><a className="vv-download" key={ext} download href={import.meta.env.BASE_URL+'vetor-viario/pesquisa/folder-'+area+'.'+ext}>{area} · {ext.toUpperCase()}</a>)}</div>
    </article>)}</div>
  </section>;
}
