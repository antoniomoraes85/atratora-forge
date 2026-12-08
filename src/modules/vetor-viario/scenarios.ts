import data from './data/scenarios.json';
export type ScenarioArea=keyof typeof data.scopes;
export const calendarLabels=['Dia comum','Feriado civil nacional','Carnaval / Paixão de Cristo / Corpus Christi','Véspera de data especial','Dia posterior a data especial'];
export const weatherLabels=['Céu claro / sol / nublado','Chuva / garoa','Neblina / nevoeiro','Outras condições','Ignorado'];
export const causeLabels=['Velocidade','Ultrapassagem','Álcool','Reação do condutor','Distância','Demais causas'];
const fixed=['01-01','04-21','05-01','09-07','10-12','11-02','11-15','11-20','12-25'];
const events:Record<number,string[]>={2024:['02-12','02-13','03-29','05-30'],2025:['03-03','03-04','04-18','06-19'],2026:['02-16','02-17','04-03','06-04'],2027:['02-08','02-09','03-26','05-27']};
const alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';
export function decode(s:string){const out:number[]=[];let n=0,m=1;for(const ch of s){const x=alphabet.indexOf(ch);if(x<0)throw Error('Dado inválido');n+=(x&31)*m;if(x<32){out.push(n);n=0;m=1;}else m*=32;}if(m!==1)throw Error('Dado incompleto');return out;}
const cells=Object.fromEntries(Object.entries(data.scopes).map(([k,v])=>[k,decode(v)]));
const infra=Object.fromEntries(Object.entries(data.infra).map(([k,v])=>[k,decode(v)]));
function expandJoint(s:string){const out=Array(4200).fill(0) as number[],pairs=decode(s);let pos=-1;for(let i=0;i<pairs.length;i+=2){pos+=pairs[i]+1;if(pos>=out.length)throw Error('Cubo inválido');out[pos]=pairs[i+1];}return out;}
const joint=Object.fromEntries(Object.entries(data.joint).map(([k,v])=>[k,expandJoint(v)]));
export const monthly=Object.fromEntries(Object.entries(data.monthly).map(([k,v])=>[k,decode(v)]));
export const evaluation=data.metrics;
export function calendarProfile(date:string){
 if(!/^\d{4}-\d{2}-\d{2}$/.test(date))return null;
 const d=new Date(date+'T00:00:00Z');if(!Number.isFinite(+d)||d.toISOString().slice(0,10)!==date||d.getUTCFullYear()<2024||d.getUTCFullYear()>2027)return null;
 const direct=(x:Date)=>{const m=x.toISOString().slice(5,10);return fixed.includes(m)?1:events[x.getUTCFullYear()]?.includes(m)?2:0};
 const day=(d.getUTCDay()+6)%7;const type=direct(d)||(direct(new Date(+d+86400000))?3:direct(new Date(+d-86400000))?4:0);return {day,type,provisional:d.getUTCFullYear()===2027};
}
export type Selection={type:number,day:number,slot:number};
export function summarize(area:ScenarioArea,f:Selection){
 const totals=Array(13).fill(0) as number[], common=Array(4).fill(0) as number[];let windows=0,commonWindows=0;const combined=Array(30).fill(0) as number[];
 for(let t=0;t<5;t++)for(let d=0;d<7;d++)for(let h=0;h<4;h++){
  if((f.type>=0&&t!==f.type)||(f.day>=0&&d!==f.day)||(f.slot>=0&&h!==f.slot))continue;
  const i=(t*7+d)*4+h;windows+=data.counts[t*7+d];for(let k=0;k<13;k++)totals[k]+=cells[area][i*13+k];
  for(let k=0;k<30;k++)combined[k]+=joint[area][i*30+k];
  if(infra[area]){commonWindows+=data.infraCounts[t*7+d];for(let k=0;k<4;k++)common[k]+=infra[area][i*4+k];}
 }
 return {combined,windows,all:totals[0],serious:totals[1],weather:totals.slice(2,7),causes:totals.slice(7,13),common:infra[area]?{windows:commonWindows,tickets:common[0],speed:common[1],crashes:common[2],serious:common[3]}:null};
}
