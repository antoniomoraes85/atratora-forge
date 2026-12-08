import { useState } from 'react';
import { MaterialGallery } from './MaterialGallery';
import { HistoricalWeek } from './HistoricalWeek';
import { Activity, BarChart3, CalendarDays, MapPin, ShieldCheck, Users, Clock3 } from 'lucide-react';
import edition from './data/edition.json';
import history from './data/historical.json';
import './vetor-viario.css';
import { InfractionsPanel } from './InfractionsPanel';
import { Predictor } from './PredictorPanel';
import { ScenarioPanel } from './ScenarioPanel';
import { days } from './predictor';

type Scope = keyof typeof edition.scopes;
type Metric = 'all' | 'serious' | 'fatal' | 'grave_nonfatal';
const labels: Record<Metric,string> = {all:'Todos os sinistros',serious:'Graves ou fatais',fatal:'Sinistros fatais',grave_nonfatal:'Graves não fatais'};
const fmt=(n:number,d=0)=>n.toLocaleString('pt-BR',{maximumFractionDigits:d});
const sections=[['panorama','Panorama'],['comparacao','Delegacias'],['preditor','Preditor'],['cenarios','Cenários'],['infracoes','Infrações'],['materiais','Folders'],['fontes','Fontes']] as const;
type Section = typeof sections[number][0];
export function VetorViario(){
 const [scope,setScope]=useState<Scope>('DEL01-RS');
 const [metric,setMetric]=useState<Metric>('all');
 const [unit,setUnit]=useState<keyof typeof edition.ranking>('DEL01-RS');
 const [active,setActive]=useState<Section>('panorama');
 const [scenarioSeed,setScenarioSeed]=useState<{area:string;date:string;slot:number;revision:number}>();
 const navigate=(id:Section)=>{setActive(id); requestAnimationFrame(()=>document.getElementById(id)?.scrollIntoView({block:'start',behavior:'auto'}));};
 const summary=edition.scopes[scope], h=history[scope];
 const ranking=Object.entries(edition.ranking).sort((a,b)=>b[1][metric]-a[1][metric]);
 const max=Math.max(1,...ranking.map(([,v])=>v[metric]));
 const pos=1+ranking.filter(([,v])=>v[metric]>edition.ranking[unit][metric]).length;
 const share=100*edition.ranking[unit][metric]/edition.scopes.RS[metric];
 return <div className="vv-page" data-active-section={active}>
  <header className="vv-head"><div className="vv-hero-copy"><span className="vv-kicker">ATRATOR / INTELIGÊNCIA VIÁRIA</span><h1>Vetor <em>Viário</em></h1><p>Dados para compreender os sinistros e apoiar a prevenção nas rodovias federais.</p><div className="vv-hero-tags"><span><ShieldCheck size={16}/> Dados abertos auditados</span><span><BarChart3 size={16}/> Estatística</span><span><Activity size={16}/> Preditor experimental</span></div></div><div className="vv-hero-art" aria-hidden="true"><svg viewBox="0 0 360 200"><defs><linearGradient id="vv-road" x2="1" y2="1"><stop stopColor="#1c3547"/><stop offset="1" stopColor="#425767"/></linearGradient></defs><path d="M60 210 Q200 110 210 -10 L285 -10 Q300 105 240 210Z" fill="url(#vv-road)" stroke="#7795a5" strokeWidth="2"/><path d="M145 210 Q255 110 248 -10" fill="none" stroke="#e8ba76" strokeWidth="3" strokeDasharray="18 14"/><path d="M20 150 80 105 130 125 195 54 245 74 320 18" fill="none" stroke="#e8ba76" strokeWidth="3"/>{[[20,150],[80,105],[130,125],[195,54],[245,74],[320,18]].map(([x,y])=><circle key={x} cx={x} cy={y} r="5" fill="#f4d59a"/>)}</svg></div></header>
  <nav className="vv-jump" aria-label="Seções do Vetor Viário">{sections.map(([id,name])=><button type="button" key={id} aria-controls={id} aria-current={active===id?'true':undefined} onClick={()=>navigate(id)}>{name}</button>)}</nav>
  <aside className="vv-note"><ShieldCheck size={22}/><div><strong>01/2024 a 10/2026 • nove arquivos conferidos com a fonte oficial</strong><p>2026 parcial. Análise independente, sem chancela institucional. Casos de gravidade indeterminada permanecem separados.</p></div></aside>
  <section className="vv-panel" id="panorama"><div className="vv-section-head"><div><span className="vv-kicker"><BarChart3 size={15}/> HISTÓRICO OBSERVADO</span><h2>Panorama de sinistros · {scope}</h2><p>Selecione a região para explorar os dados registrados.</p></div><label className="vv-field">Região<select value={scope} onChange={e=>setScope(e.target.value as Scope)}>{Object.keys(edition.scopes).map(s=><option key={s}>{s}</option>)}</select></label></div>
  <div className="vv-kpis">{(Object.keys(labels) as Metric[]).map(k=><article key={k}><small>{labels[k]}</small><strong>{fmt(summary[k])}</strong><small>{k==='all'?'Ocorrências distintas':fmt(100*summary[k]/summary.all,1)+'% do total registrado'}</small></article>)}</div>
  <div className="vv-inline-stats"><span><Users size={18}/> <b>{fmt(h.deaths)}</b> pessoas mortas</span><span><Activity size={18}/> <b>{fmt(h.severe_injuries)}</b> feridos graves</span><span><Clock3 size={18}/> <b>{days[h.peak_day]}, {h.peak_hour}h</b> picos marginais (dia e hora separados)</span></div>
  <div className="vv-split"><div><h3>Quando ocorreram os graves ou fatais</h3><p>Contagem histórica por janela de 6 horas.</p><HistoricalWeek key={scope} weekly={h.weekly}/></div><div><h3>Causas registradas mais frequentes</h3><p>Graves ou fatais • causa registrada na base por ocorrência.</p><div className="vv-causes">{Object.entries(h.causes).map(([cause,v])=><div key={cause}><div><span>{cause}</span><b>{fmt(v)}</b></div><div className="vv-track"><div className="vv-bar" style={{width:100*v/Math.max(...Object.values(h.causes))+'%'}}/></div></div>)}</div></div></div><p className="vv-foot">Gravidade potencialmente indeterminada na base expandida: {fmt(summary.indeterminate)}. Não classificar como comprovadamente leve.</p></section>
  <section className="vv-panel" id="comparacao"><div className="vv-section-head"><div><span className="vv-kicker"><MapPin size={15}/> DEMANDA REGISTRADA</span><h2>Comparação entre delegacias do RS</h2><p>O ranking e os indicadores abaixo mudam juntos.</p></div><label className="vv-field">Delegacia de referência<select value={unit} onChange={e=>setUnit(e.target.value as keyof typeof edition.ranking)}>{Object.keys(edition.ranking).sort().map(name=><option key={name}>{name}</option>)}</select></label><label className="vv-field">Indicador<select value={metric} onChange={e=>setMetric(e.target.value as Metric)}>{(Object.keys(labels) as Metric[]).map(k=><option value={k} key={k}>{labels[k]}</option>)}</select></label></div>
  <div className="vv-kpis vv-rank-kpis"><article><small>{unit} no indicador selecionado</small><strong>{pos}ª posição</strong><small>{labels[metric]}</small></article><article><small>Participação da {unit}</small><strong>{fmt(share,1)}%</strong><small>Do total estadual deste indicador</small></article><article><small>Maior volume</small><strong>{ranking[0][0]}</strong><small>{fmt(max)} sinistros</small></article></div>
  <div className="vv-ranking" aria-label={labels[metric]}>{ranking.map(([name,v])=><div key={name} className={'vv-row'+(name===unit?' vv-row-focus':'')}><span>{1+ranking.filter(([,x])=>x[metric]>v[metric]).length}º</span><span>{name}</span><div className="vv-track"><div className={name===unit?'vv-bar vv-focus':'vv-bar'} style={{width:100*v[metric]/max+'%'}} /></div><strong>{fmt(v[metric])}</strong></div>)}</div><p className="vv-foot">Contagens de sinistros distintos, não horas trabalhadas, risco individual ou dimensionamento comprovado do efetivo.</p></section>
  <Predictor onExplore={(area,date,slot)=>{setScenarioSeed(p=>({area,date,slot,revision:(p?.revision??0)+1}));navigate('cenarios');}}/>
  <ScenarioPanel key={scenarioSeed?.revision??0} seed={scenarioSeed} onReturn={()=>navigate('preditor')}/>
  <InfractionsPanel/>
  <MaterialGallery/>
  <section className="vv-panel" id="fontes"><span className="vv-kicker"><CalendarDays size={15}/> AUDITORIA</span><h2>Fontes e rastreabilidade</h2><p>{fmt(edition.rows)} linhas da base expandida. Os dados por ocorrência foram reconciliados com as modalidades por pessoa.</p><p><a href={edition.source_url} target="_blank" rel="noreferrer">Portal oficial PRF</a> · <a href={edition.dictionary_url} target="_blank" rel="noreferrer">Dicionário oficial</a> · <a href="https://github.com/antoniomoraes85/atratora-forge/blob/main/docs/vetor-viario/fontes-2026-10.json" target="_blank" rel="noreferrer">Manifesto dos nove arquivos</a></p><details><summary>Arquivos e SHA-256</summary>{edition.files.map(f=><p key={f.name}>{f.name} — {fmt(f.rows)} linhas<br/><code>{f.sha256}</code></p>)}</details><p>Plataforma independente. Nenhum microdado publicado.</p></section>
 </div>;
}