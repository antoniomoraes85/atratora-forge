# Roadmap Evolutivo — Vetor Forense

Plano de lançamento e evolução contínua da plataforma **Vetor Forense**, desenvolvida pela **ATRATOR**.

---

> **Refinamento visual V7 — implementado em código (02/11/2026):** VT desenhado → escrita de “Vetor Forense” → lupa binária sobreposta durante a vinheta de entrada; anel luminoso do buraco negro com movimento orbital perceptível, preservando a arte e fluxo Matrix. **Nenhum módulo adicional foi liberado.** [Registro técnico](VT_INTRO_DISCO_ORBITAL_V7_20261102.md).

> **Portal institucional V6 — entregue em código (02/11/2026):** menu por quatro áreas, página de funcionalidades com imagens, missão/visão/valores, FAQ, Roadmap e Contato; introdução VT por sessão e movimento luminoso no disco do buraco negro. Esses recursos são **interface e apresentação institucional**, não módulos de perícia digital. As duas ferramentas operacionais permanecem dinâmica veicular e conversor `.croqui`. A ordem científica/comercial das futuras frentes continua Evidence → Reports → Mobile → Media/Documents. [Registro da V6](PORTAL_INSTITUCIONAL_ANIMACOES_20261102.md).

> **Nota de alinhamento — 31/10/2026:** os marcos V0.1–V1.0 abaixo documentam o roadmap histórico de croquis, cartografia e dinâmica veicular; **não representam a ordem comercial atual**. O foco prioritário novo é **Evidence → Reports → Mobile → Media/Documents**, sem descontinuar as funções existentes. O plano e os limites de maturidade ficam em [PRODUCT_STRATEGY_EVIDENCE_20261031.md](PRODUCT_STRATEGY_EVIDENCE_20261031.md). O desenho da dashboard foi atualizado, mas as funcionalidades digitais **não foram implementadas**.

## V0.1 — Fundação Premium + Conversor `.croqui`
- [x] Fundação profissional da plataforma web (React 18, TypeScript, Vite).
- [x] Dashboard premium e responsiva (Grafite, aço e ouro ATRATOR, microinterações).
- [x] Arquitetura modular extensível.
- [x] Primeira ferramenta funcional: **Conversor de Imagem para `.CROQUI`** (local-first).
- [x] Preservação do baseline legacy validado em `legacy/converter-v0.1.html`.
- [x] Isolamento de dados e proteção de documentos institucionais no `.gitignore`.
- [x] Testes unitários e de regressão do serializador Fabric.js / `.croqui`.
- [x] Preparação para publicação no GitHub Pages via GitHub Actions.

---

## V0.2 — Sistema de Projetos Locais e Armazenamento
- [ ] Gerenciador de projetos no navegador utilizando IndexedDB / LocalStorage.
- [ ] Exportação e importação de pacotes de projeto `.atratora`.
- [ ] Histórico de conversões e reutilização de ativos sem envio ao servidor.
- [ ] Metadados de caso: número de registro, data/hora, operador e anotações.

---

## V0.3 — Vetor Forense & Map Studio (Versão Atual)
- [x] Vetor Forense: Ferramenta ativa de análise técnica de velocidade e dinâmica.
- [x] Vetor Forense: Motor determinístico de cálculos físicos, base técnica e índices de confiabilidade.
- [ ] Map Studio: Busca e inserção de coordenadas geográficas (Lat/Long, UTM, marcos quilométricos).
- [ ] Map Studio: Integração com camadas de mapas livres (OpenStreetMap, ortofotos de satélite públicas).
- [ ] Map Studio: Ferramenta de enquadramento, escala métrica e rotação orientada ao norte.
- [ ] Map Studio: Captura de mapa base em alta resolução e envio direto para conversão `.croqui`.

---

## V0.4 — Croqui Studio (Editor Vetorial Independente)
- [ ] Canvas interativo vetorial completo (Fabric.js / Konva / SVG nativo).
- [ ] Biblioteca de elementos paramétricos:
  - Vias, pistas duplas, acostamentos, canteiros centrais e rotatórias.
  - Faixas de pedestres, marcas de canalização e sinalização viária.
  - Biblioteca de veículos dimensionados (automóveis, caminhões, motocicletas, ônibus).
  - Trajetórias, pontos de impacto e vestígios periciais (frenagens, derrapagens).
  - Legendas automáticas e cotas métricas de amarração.

---

## V0.5 — Exportação Multiobjeto e Adaptadores Neutros
- [ ] Modelo canônico de objetos internos da Vetor Forense.
- [ ] Adaptador multiobjeto para exportação `.croqui` (gerando grupos, caminhos e textos nativos do LPST).
- [ ] Exportadores alternativos: SVG vetorial, PDF pericial com alta resolução e imagem PNG.
- [ ] Importador reverso de arquivos `.croqui` para edição dentro do Croqui Studio.

---

## V0.6 — Domínio de Acidentes de Trânsito (`traffic-accidents`)
- [ ] Módulo com regras e boas práticas derivadas dos manuais periciais (ex.: M-015, M-041).
- [ ] Checklist pericial de campo e levantamento de dados no local.
- [ ] Cálculo de amarração pericial por triangulação e coordenadas polares.
- [ ] Estimativa preliminar de velocidades por marcas de derrapagem (fórmulas de física forense).

---

## V0.7 — Dynamics (Modelagem Cinemática e Temporal)
- [ ] Simulação temporal da cinemática pré e pós-impacto.
- [ ] Linha do tempo visual de eventos e trajetórias.
- [ ] Verificação de zonas de visibilidade e obstruções ópticas para condutores.

---

## V0.8 — Validation Engine (Motor de Validação Técnica)
- [ ] Validador automatizado de consistência de relatórios e croquis.
- [ ] Detecção de conflitos de geometria (veículos fora da pista sem justificativa, dimensões incompatíveis).
- [ ] Conformidade com normas técnicas de sinalização e engenharia de tráfego.

---

## V0.9 — Documents (Automação de Laudos e Documentos Estruturados)
- [ ] Geração dinâmica de laudos periciais e relatórios técnicos a partir dos dados do projeto.
- [ ] Templates customizáveis para engenharia civil, segurança viária e perícia privada.
- [ ] Inclusão automática de croquis, coordenadas, ortofotos e anexos fotográficos.

---

## V1.0 — Plataforma Estável e Extensível
- [ ] Arquitetura de plugins para terceiros e empresas parceiras.
- [ ] Sincronização opcional segura em nuvem privada (Self-Hosted / Cloud da ATRATOR).
- [ ] Suporte multi-idioma (Português, Espanhol, Inglês).
- [ ] Suíte completa de auditoria, conformidade e certificação técnica.

## Laboratório longitudinal
Concluídos: ingestão, auditoria por hash, análises e ablações A–D. Pendentes: reconciliação com Anuário, vigência das circunscrições, exposição e teste prospectivo.
