import data from './data/scenarios.json';
export type ScenarioArea=keyof typeof data.scopes;
export type Filter={kind:number;day:number;slot:number};
export const calendarLabels=['Dias comuns','Datas especiais selecionadas','Dias adjacentes (±1 dia)'];
export const scenarioAreas=Object.keys(data.scopes) as ScenarioArea[];
const events:Record<string,string>=data.events;
export function dateContext(value:string){
 if(!/^\d{4}-\d{2}-\d{2}$/.test(value)||value<'2024-01-01'||value>'2026-12-31')return null;
 const d=new Date(value+'T00:00:00Z');
 if(!Number.isFinite(d.getTime())||d.toISOString().slice(0,10)!==value)return null;
 const adjacent=[-1,1].map(i=>events[new Date(d.getTime()+i*86400000).toISOString().slice(0,10)]).filter(Boolean);
 return {kind:events[value]?1:adjacent.length?2:0,day:(d.getUTCDay()+6)%7,name:events[value]??(adjacent.length?'Adjacente a '+adjacent.join(' / '):'Dia comum no calendário selecionado'),month:d.getUTCMonth()};
}
export function summarize(area:ScenarioArea,f:Filter,common=false){
 const d=data.scopes[area],den=common?data.infDenom:data.denom;
 const counts=common?d.common:d.cube,width=common?2:9;
 const inf=common?d.infractions:null;
 if(!counts)return null;
 const totals=Array<number>(width).fill(0);
 let windows=0,days=0,matched=0,referenceValid=true,infractions=0,speed=0;
 for(let k=0;k<3;k++){if(f.kind!==-1&&f.kind!==k)continue;
 for(let w=0;w<7;w++){if(f.day!==-1&&f.day!==w)continue;
 const n=den[k*7+w];days+=n;
 for(let s=0;s<4;s++){if(f.slot!==-1&&f.slot!==s)continue;
 const idx=(k*7+w)*4+s,offset=idx*width;
 for(let j=0;j<width;j++)totals[j]+=counts[offset+j];
 windows+=n;
 if(n>0){if(den[w]>0)matched+=n*counts[(w*4+s)*width+1]/den[w];else referenceValid=false;}
 if(inf){infractions+=inf[idx*2];speed+=inf[idx*2+1];}
 }}}
 return {totals,days,windows,rate:windows?100*totals[1]/windows:null,matchedRate:windows&&referenceValid?100*matched/windows:null,infractions:inf?infractions:null,speed:inf?speed:null};
}
export {data as scenarioData};