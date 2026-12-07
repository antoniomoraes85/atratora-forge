import { useState } from 'react';
import edition from './data/edition.json';
import './vetor-viario.css';

type Scope = keyof typeof edition.scopes;
type Metric = 'all' | 'serious' | 'fatal' | 'grave_nonfatal';
const labels: Record<Metric,string> = { all:'Todos os sinistros', serious:'Graves ou fatais', fatal:'Sinistros fatais', grave_nonfatal:'Graves não fatais' };
const fmt = (n:number) => n.toLocaleString('pt-BR');

export function VetorViario() {
  const [scope,setScope] = useState<Scope>('DEL01-RS');
  const [metric,setMetric] = useState<Metric>('all');
  const summary = edition.scopes[scope];
  const ranking = Object.entries(edition.ranking).sort((a,b)=>b[1][metric]-a[1][metric]);
  const max = Math.max(1,...ranking.map(([,v])=>v[metric]));
  return <main className="vv-page">
    <header className="vv-head"><span>ATRATOR / INTELIGÊNCIA VIÁRIA</span><h1>Vetor Viário</h1><p>Estatística de sinistros, prevenção e demanda de atendimento nas rodovias federais.</p></header>
    <aside className="vv-note"><strong>Edição preliminar • janeiro/2024 a outubro/2026</strong><p>{edition.provenance} Dados agregados; 2026 parcial. A classificação de gravidade está em auditoria.</p></aside>
    <label>Recorte geográfico <select value={scope} onChange={e=>setScope(e.target.value as Scope)}>{Object.keys(edition.scopes).map(s=><option key={s}>{s}</option>)}</select></label>
    <section className="vv-kpis" aria-label="Indicadores">
      {(Object.keys(labels) as Metric[]).map(k=><article key={k}><small>{labels[k]}</small><strong>{fmt(summary[k])}</strong></article>)}
    </section>
    <p>Gravidade potencialmente indeterminada: {fmt(summary.indeterminate)} sinistros. Não tratar como casos comprovadamente leves.</p>
    <section className="vv-panel"><h2>Comparação entre delegacias do RS</h2><label>Indicador <select value={metric} onChange={e=>setMetric(e.target.value as Metric)}>{(Object.keys(labels) as Metric[]).map(k=><option value={k} key={k}>{labels[k]}</option>)}</select></label>
      <div className="vv-ranking">{ranking.map(([name,v])=><div key={name} className="vv-row"><span>{name}</span><div className="vv-track"><div className={name==='DEL01-RS'?'vv-bar vv-focus':'vv-bar'} style={{width:100*v[metric]/max+'%'}} /></div><strong>{fmt(v[metric])}</strong></div>)}</div>
      <p>Contagens de sinistros distintos; não representam horas trabalhadas, risco por veículo ou necessidade comprovada de efetivo.</p>
    </section>
    <section className="vv-panel"><h2>Previsão de sinistros</h2><p><strong>Em pesquisa — não operacional.</strong> O módulo futuro avaliará padrões espaço-temporais e modelos prospectivos com teste temporal independente. Nenhum risco ou previsão validada é apresentado nesta edição.</p></section>
    <section className="vv-panel"><h2>Materiais de divulgação</h2><p>Peças preliminares para revisão. Não são comunicação oficial da PRF.</p><div className="vv-downloads">{['ranking.svg','folder-feed.svg','folder-story.svg'].map(f=><a key={f} href={import.meta.env.BASE_URL+'vetor-viario/2026-10/'+f} download>{f}</a>)}</div></section>
    <section className="vv-panel"><h2>Fontes e rastreabilidade</h2><p>{fmt(edition.rows)} linhas de origem.</p><p><a href={edition.source_url} target="_blank" rel="noreferrer">Portal oficial de dados abertos da PRF</a> · <a href={edition.dictionary_url} target="_blank" rel="noreferrer">Dicionário oficial</a></p><details><summary>Arquivos e SHA-256</summary>{edition.files.map(f=><p key={f.name}>{f.name} — {fmt(f.rows)} linhas<br/><code>{f.sha256}</code></p>)}</details><p>Plataforma independente, sem chancela institucional. Sem microdados publicados.</p></section>
  </main>;
}
