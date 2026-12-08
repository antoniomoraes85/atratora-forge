# Explorador de cenários — dezembro de 2026

- Consultas por data equivalente, calendário, dia e horário; marginais meteorológicas e causas; comparação de infrações e sinistros no período comum; série mensal e avaliação retrospectiva do calendário. Preditor anterior preservado.

# Revisão mobile — Vetor Viário

- Navegação por seção, controles maiores, leitura de janelas por dia, ranking responsivo, prévia e compartilhamento de folders, correção de margens duplicadas.
- Melhorias na navegação e legibilidade geral em celulares. Sem mudanças nas bases ou modelo.

# Vitrine técnica — revisão dos ícones

- Substitui miniaturas raster por sete ilustrações técnicas SVG individuais, maiores e com nitidez independente de resolução.
- Preserva rotas, estado das ferramentas e modelo científico.

# Vetor Viário — apresentação premium

- Banner de alto contraste, leitura intuitiva por 100 janelas, heatmap clicável, histórico e causas, ranking sincronizado e galeria de divulgação com SVG/PNG.
- Ícones 3D realistas e leves nos cards da plataforma.
- Gerador de cinco peças baseado nos agregados; modelo científico preservado.

# Rodada 2 — Preditor experimental e ícones funcionais

- Coeficientes estimados e testados temporalmente sobre datatran 2024–2026, interface local, mapa semanal, métricas e testes unitários.
- Vitrine de funcionalidades com ícones vetoriais em vez de fotos; atalho Vetor Viário na Home.
- Validação completa do build e procedência oficial pendentes; não publicar como previsão operacional.

# Piloto Vetor Viário — 07/12/2026 (branch de revisão)

- Novo módulo estatístico, agregados preliminares e gráficos SVG; publicação condicionada à validação de fontes e testes. Previsão ainda não implementada.

# CHANGELOG

Todas as alterações notáveis neste projeto serão documentadas neste arquivo.

O formato baseia-se em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.0.0/),
e este projeto adere ao [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [0.3.0] - Vetor Forense

### Adicionado
- Vetor Forense como nova ferramenta ativa de análise técnica de velocidade e dinâmica.
- Wizard estruturado para criação de análises.
- Cadastro de veículos, via e vestígios.
- Motor determinístico de cálculos físicos.
- Processamento de múltiplos trechos de dissipação.
- Seleção automática de métodos aplicáveis.
- Base técnica parametrizada e rastreável.
- Índices IFT, ICA e IAE.
- Persistência local das análises.
- Exportação estruturada.
- Resultado técnico automatizado.
- Integração com Home, catálogo de ferramentas e roteamento.

### Alterado
- Home reorganizada para priorizar ferramentas efetivamente disponíveis.
- Diretório de ferramentas atualizado para destacar funcionalidades ativas.
- Documentação atualizada para refletir o estado real da plataforma.

## [0.2.1] - Interactive Learning System
### Adicionado
- **Sistema Interativo de Tutoriais**: Novo motor de passo-a-passo (`InteractiveGuide`, `TourOverlay`, `GuideStepper`, `GuideStage`) que se sobrepõe às ferramentas reais ou simula interações para os módulos conceituais.
- **Modo Guiado no Conversor .CROQUI**: Botão "? Como usar" injetado na própria ferramenta, iniciando o tutorial sem bloqueio (permitindo cliques na interface real, com gating visual).

## [0.2.0] - Atratora Forge Premium Foundation
### Adicionado
- **Nova Identidade Visual Premium**: Adotado um novo design system técnico e sofisticado (dark theme, paleta com grafite profundo, azul petróleo, ciano elétrico e violeta).
- **Background Técnico Parallax**: Novo fundo da Home com circuitos, trilhas PCB e glow dinâmico sensível ao mouse (com respeito a `prefers-reduced-motion`).
- **Sistema de Guias Visuais**: Nova seção "Guias" no menu (`/guides`) com tutoriais visuais e interfaces conceituais dos módulos planejados.
- **Componentes de Guias**: `GuideCard`, `GuideViewer` (modal com zoom, download e navegação por teclado), e sistema de configuração central `guides.ts`.
- **Placeholder de Imagens**: Estrutura `public/guides/` configurada para receber os PNGs dos guias (atualmente com imagens vazias geradas localmente para permitir build/test limpo).
- **Novas Ferramentas no Catálogo**: "Field Toolkit" e "Business Automation" adicionadas ao roadmap visível na plataforma (`tools.ts`).
- **Versão 0.2.0**: Atualização oficial da versão na plataforma (package.json, Header, textos).

### Alterado
- **Home**: Reescrita para comunicar um foco mais amplo (soluções técnicas, operacionais e analíticas), não limitando o escopo ao setor rodoviário.
- **Header e Footer**: Remoção de textos institucionais / engine version obsoletos. Adição de badges corporativos elegantes (Processamento Local, Privacidade).
- **Sidebar**: Texto "Ambiente Offline" substituído por "Processamento local", mantendo o conceito corporativo.
- **Tools.tsx**: Refatoração completa da página de ferramentas para suportar a nova paleta de cores (accent colors por categoria), novo visual de cards e suporte à busca robusta pelas novas categorias.
- **Tipografia e Cores Globais**: `variables.css` e `global.css` expandidos para suportar `btn-ghost`, `btn-outline`, utilitários responsivos avançados e animações CSS.
- **Dynamics Description**: Removido o termo "relações de causalidade", alterado para "relações espaciais ou temporais" para evitar falsas inferências causais.

## [0.1.1] - Correções de Infraestrutura
### Adicionado
- Script `lint` configurado no `package.json`.
- `.eslintrc.json` configurado (compatível com a versão 8.x).
### Alterado
- `tests/private-fixtures` adicionado ao `.gitignore` para dados confidenciais.

## [0.1.0] - Lançamento Inicial (Fundação)
### Adicionado
- Inicialização do projeto Vite/React/TypeScript.
- Configuração de roteamento (React Router Hash).
- Ferramenta *Conversor .CROQUI* com integração Fabric.js (adaptador de interface local).
- Sistema de testes unitários (Vitest) validando estrutura do serializador JSON.
- Documentação central da arquitetura.

## Pesquisa longitudinal de infrações e sinistros

Conferência dos 31 CSVs com a PRF, série mensal por UF, comparação temporal e espacial de modelos, simulação educativa e folders Brasil/RS. A edição registra a lacuna de junho de 2024 e a diferença de 89 registros para o Anuário de 2025.

Coleção de dez temas em 4:5 e 9:16, simulação em três sementes, XGBoost, calibração de contagens e perfis anuais por UF.
