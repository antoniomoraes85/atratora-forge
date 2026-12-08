import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { renderToStaticMarkup } from 'react-dom/server';
import { MemoryRouter } from 'react-router-dom';
import { FeatureShowcase } from '../src/components/features/FeatureShowcase';
describe('Vitrine técnica',()=>{
 it('usa sete SVGs independentes, escaláveis e sem sprite de baixa resolução',()=>{
  const html=renderToStaticMarkup(<MemoryRouter><FeatureShowcase /></MemoryRouter>);
  for(const name of ['dynamics','croqui','viario','evidence','reports','mobile','map']){
   expect(html).toContain('feature-icons/technical/'+name+'.svg');
   const svg=readFileSync('public/feature-icons/technical/'+name+'.svg','utf8');
   expect(svg).toContain('viewBox="0 0 300 180"');
   expect(svg).not.toMatch(/<script|<image|data:image/);
  }
  expect(html).not.toContain('realistic.webp');
 });
});
