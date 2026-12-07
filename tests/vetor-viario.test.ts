import { describe, it, expect } from 'vitest';
import edition from '../src/modules/vetor-viario/data/edition.json';
describe('Vetor Viário — integridade agregada',()=>{
  it('reconcilia gravidade e ranking estadual',()=>{
    for (const scope of Object.values(edition.scopes)) {
      expect(scope.serious).toBe(scope.fatal+scope.grave_nonfatal);
      expect(scope.serious+scope.indeterminate).toBeLessThanOrEqual(scope.all);
    }
    for (const k of ['all','serious','fatal','grave_nonfatal','indeterminate'] as const)
      expect(Object.values(edition.ranking).reduce((s,r)=>s+r[k],0)).toBe(edition.scopes.RS[k]);
    expect(edition.files.reduce((s,f)=>s+f.rows,0)).toBe(edition.rows);
    expect(edition.files.reduce((s,f)=>s+f.accidents,0)).toBe(edition.scopes.Brasil.all);
  });
});