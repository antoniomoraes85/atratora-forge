import { useState } from 'react';
import { days, slots } from './predictor';
export function HistoricalWeek({weekly}:{weekly:number[]}){
 const [day,setDay]=useState<number>(()=>{const i=weekly.indexOf(Math.max(...weekly));return Math.floor(i/4)});
 const peak=Math.max(...weekly,1);
 const fmt=(v:number)=>v.toLocaleString('pt-BR');
 const color=(v:number)=>{const t=v/peak;return {background:t>.68?'#8b5627':t>.42?'#d8aa69':'#f3e7d1',color:t>.68?'#fff':'#182632'}};
 return <><div className="vv-heat-scroll vv-desktop-week"><table className="vv-heat"><thead><tr><th scope="col">Dia</th>{slots.map(s=><th scope="col" key={s}>{s}</th>)}</tr></thead><tbody>{days.map((d,i)=><tr key={d}><th scope="row">{d}</th>{slots.map((s,j)=><td key={s} style={color(weekly[i*4+j])}>{fmt(weekly[i*4+j])}</td>)}</tr>)}</tbody></table></div>
 <div className="vv-mobile-week"><label className="vv-field">Dia da semana<select value={day} onChange={e=>setDay(Number(e.target.value))}>{days.map((d,i)=><option value={i} key={d}>{d} · {fmt(weekly.slice(i*4,i*4+4).reduce((a,b)=>a+b,0))}</option>)}</select></label><div className="vv-day-grid">{slots.map((s,j)=><div className="vv-day-cell" key={s} style={color(weekly[day*4+j])}><span>{s}</span><strong>{fmt(weekly[day*4+j])}</strong><span>sinistros</span></div>)}</div><details><summary>Ver matriz semanal completa</summary><div className="vv-heat-scroll"><table className="vv-heat"><thead><tr><th scope="col">Dia</th>{slots.map(s=><th scope="col" key={s}>{s}</th>)}</tr></thead><tbody>{days.map((d,i)=><tr key={d}><th scope="row"><abbr title={d}>{d.slice(0,3)}</abbr></th>{slots.map((s,j)=><td key={s} style={color(weekly[i*4+j])}>{fmt(weekly[i*4+j])}</td>)}</tr>)}</tbody></table></div></details></div>
 <small>Escala relativa à região; não é risco por veículo.</small></>;
}
