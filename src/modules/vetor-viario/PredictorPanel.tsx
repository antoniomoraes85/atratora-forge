import { useState } from 'react';
import { models, cutoff, forecast, days, slots, type Area } from './predictor';
import data from './data/predictor.json';
const fmt=(n:number,d=3)=>n.toLocaleString('pt-BR',{maximumFractionDigits:d,minimumFractionDigits:d});
export function Predictor(){
  const [area,setArea]=useState<Area>('DEL01-RS');
  const [date,setDate]=useState(()=>new Date().toISOString().slice(0,10)>cutoff?new Date().toISOString().slice(0,10):'2026-11-01');
  const [slot,setSlot]=useState(2);
  const model=models[area];
  let expected:number|null=null;
  try{expected=forecast(area,date,slot)}catch{/* invalid dates remain unestimated */}
  const max=Math.max(...model.rates,0.001);
  const gain=100*(1-model.model.mae/model.baseline.mae);
  return <section className="vv-panel" id="preditor">
    <h2>Preditor de Sinistros</h2>
    <p><strong>Experimental • contagem esperada, não alerta operacional.</strong> Modelo de referência baseado em padrões semanais, com teste temporal. Não utiliza condições atuais de tráfego, clima ou infraestrutura.</p>
    <div className="vv-predict-filters">
      <label>Área <select value={area} onChange={e=>setArea(e.target.value as Area)}>{Object.keys(models).map(k=><option key={k}>{k}</option>)}</select></label>
      <label>Data <input type="date" min="2026-11-01" value={date} onChange={e=>setDate(e.target.value)} /></label>
      <label>Janela <select value={slot} onChange={e=>setSlot(Number(e.target.value))}>{slots.map((s,i)=><option key={s} value={i}>{s}</option>)}</select></label>
    </div>
    <div className="vv-kpis"><article><small>Sinistros graves ou fatais esperados por janela</small><strong>{expected===null?'—':fmt(expected)}</strong><small>{expected===null?'Data inválida ou anterior ao corte.':'Média estimada, não número certo de eventos.'}</small></article><article><small>Erro absoluto médio no teste</small><strong>{fmt(model.model.mae)}</strong><small>Referência constante: {fmt(model.baseline.mae)}</small></article><article><small>Redução de MAE contra referência</small><strong>{fmt(gain,1)}%</strong><small>{gain<2?'Ganho pequeno ou inexistente.':'Ganho observado no teste temporal.'}</small></article></div>
    <h3>Perfil semanal estimado</h3><p>Escala relativa à própria área; cada célula mostra a média esperada. As cores não representam risco individual.</p>
    <div className="vv-heat-scroll"><table className="vv-heat"><thead><tr><th>Dia</th>{slots.map(s=><th key={s}>{s}</th>)}</tr></thead><tbody>{days.map((day,i)=><tr key={day}><th>{day}</th>{slots.map((s,j)=>{const v=model.rates[i*4+j];return <td key={s} style={{background:'rgba(184,137,66,'+(0.12+0.68*v/max)+')',color:'#172431'}}>{fmt(v)}</td>})}</tr>)}</tbody></table></div>
    <details><summary>Metodologia, métricas e fontes</summary><p>{data.method} Teste de {model.test_windows} janelas, {model.test_events} eventos observados. RMSE: {fmt(model.model.rmse)} vs {fmt(model.baseline.rmse)}. Deviance de Poisson: {fmt(model.model.mean_poisson_deviance)} vs {fmt(model.baseline.mean_poisson_deviance)}. Regularização α={model.alpha}. {model.model.mean_poisson_deviance>=model.baseline.mean_poisson_deviance?'A referência constante teve deviance igual ou melhor; não usar como evidência de vantagem preditiva.':''}</p><p>O modelo não distingue feriados, meses nem trechos específicos; repete o padrão semanal. Não é calibrado como probabilidade. Contagem zero pressupõe cobertura contínua dos registros. Corte {cutoff}. {data.source_status}</p>{data.sources.map(f=><p key={f.name}>{f.name} · {f.rows.toLocaleString('pt-BR')} registros · SHA-256 <code>{f.sha256}</code></p>)}</details>
  </section>
}
