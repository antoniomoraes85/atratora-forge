import { describe,it,expect } from 'vitest';
import { models,forecast } from '../src/modules/vetor-viario/predictor';
describe('Preditor de Sinistros',()=>{
 it('cobre Brasil, RS e 13 delegacias com 28 janelas válidas',()=>{
  expect(Object.keys(models)).toHaveLength(15);
  for(const model of Object.values(models)){expect(model.rates).toHaveLength(28);expect(model.rates.every(v=>Number.isFinite(v)&&v>=0)).toBe(true);expect(model.test_windows).toBe(1216);}
 });
 it('seleciona segunda-feira e valida a data',()=>{
  expect(forecast('DEL01-RS','2026-12-07',2)).toBe(models['DEL01-RS'].rates[2]);
  expect(forecast('DEL01-RS','2026-12-14',2)).toBe(forecast('DEL01-RS','2026-12-07',2));
  expect(()=>forecast('RS','2026-10-31',0)).toThrow();
  expect(()=>forecast('RS','2026-11-31',0)).toThrow();
  expect(()=>forecast('RS','2026-12-07',4)).toThrow();
 });
});