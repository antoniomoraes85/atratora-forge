import {describe,it,expect} from 'vitest';
import {readFileSync} from 'node:fs';
import edition from '../src/modules/vetor-viario/data/edition.json';
describe('Divulgação premium',()=>{
 it('contém as cinco peças e fonte explícita',()=>{
 for(const file of ['ranking','folder-feed','folder-story','causas','preditor']){
 const svg=readFileSync('public/vetor-viario/2026-10/'+file+'.svg','utf8');
 expect(svg).toContain('Dados Abertos da PRF');
 expect(svg).toContain('sem chancela institucional');
 expect(svg).toContain('01/2024 a 10/2026');
 }
 });
 it('reconcilia ranking com os dados e diferencia estimativa de probabilidade',()=>{
 const ranking=readFileSync('public/vetor-viario/2026-10/ranking.svg','utf8');
 expect(ranking).toContain(edition.ranking['DEL01-RS'].all.toLocaleString('pt-BR'));
 expect(ranking).toContain(edition.ranking['DEL08-RS'].all.toLocaleString('pt-BR'));
 expect(readFileSync('public/vetor-viario/2026-10/preditor.svg','utf8')).toContain('não probabilidade');
 });
});