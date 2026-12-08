import data from './data/predictor.json';
export const models = data.models;
export const cutoff = data.cutoff;
export type Area = keyof typeof models;
export const days = ['Segunda','Terça','Quarta','Quinta','Sexta','Sábado','Domingo'];
export const slots = ['00–06h','06–12h','12–18h','18–24h'];
export function forecast(area:Area,date:string,slot:number):number {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date) || date <= cutoff || !Number.isInteger(slot) || slot<0 || slot>3) throw new Error('Informe uma data após o corte e janela válida.');
  const d = new Date(date+'T00:00:00Z');
  if (!Number.isFinite(d.getTime()) || d.toISOString().slice(0,10)!==date) throw new Error('Data inválida.');
  return models[area].rates[((d.getUTCDay()+6)%7)*4+slot];
}
