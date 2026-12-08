import {describe,it,expect} from 'vitest';
import {renderToStaticMarkup} from 'react-dom/server';
import {readFileSync} from 'node:fs';
import {VetorViario} from '../src/modules/vetor-viario/VetorViario';
describe('Vetor Viário no celular',()=>{
 it('mantém as cinco seções navegáveis, matriz completa e controles por dia',()=>{const html=renderToStaticMarkup(<VetorViario/>);for(const id of ['panorama','comparacao','preditor','materiais','fontes']){expect(html).toContain('aria-controls="'+id+'"');expect(html).toContain('id="'+id+'"');}expect(html).toContain('Explorar dia da semana');expect(html).toContain('Ver matriz semanal completa');expect(html).toContain('Baixar PNG');});
 it('não aplica padding global a todos os main e usa áreas clicáveis',()=>{const css=readFileSync('src/modules/vetor-viario/vetor-viario.css','utf8');expect(css).toContain('min-height:48px');expect(css).toContain('data-active-section="preditor"');expect(readFileSync('src/components/layout/Layout.tsx','utf8')).toContain('.vf-app-content');});
});
