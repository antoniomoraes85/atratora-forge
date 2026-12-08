# Vetor Viário — módulo de inteligência e segurança viária

Decisão de arquitetura: atratora-forge é a fonte canônica do módulo; ACIDENTES ficará como referência histórica/ponte. O front-end React/Vite mantém arquitetura local-first, sem telemetria. Processamento Python offline produz agregados pequenos, que o front-end lê estaticamente. Não versionar CSVs brutos, dados pessoais, dados restritos, modelos com dados sensíveis nem escalas.

## Fontes
- PRF, Dados Abertos: https://www.gov.br/prf/pt-br/acesso-a-informacao/dados-abertos/dados-abertos-da-prf
- PRF, dicionário: https://www.gov.br/prf/pt-br/acesso-a-informacao/dados-abertos/dicionario-acidentes
- DNIT: https://www.gov.br/dnit/pt-br/assuntos/infraestrutura-rodoviaria/sinistros-de-transito
- ANTT: https://dados.antt.gov.br/

Somente dados abertos com fonte oficial verificável. A edição piloto é derivada de CSVs fornecidos ao projeto; equivalência com download oficial ainda deve ser verificada antes de merge/deploy público. Portal informa atualização mensal. Registrar URL direta de cada arquivo, data de download, SHA-256, cobertura e versão, condições de reutilização, auditoria de esquema. Dados de 2026 até 31/10. 

## Resultados preliminares
206.943 acidentes distintos no Brasil; 58.298 graves ou fatais, 14.833 fatais. RS: 13.888; 3.084 graves ou fatais. DEL01-RS: 2.789, 363 graves ou fatais. DEL08-RS tem 1.562 no total, 419 graves/fatais. DEL01 tem 78,6% a mais no total que a segunda. A demanda de atendimento não é carga total de trabalho. A gravidade foi inferida por indicadores de óbitos, feridos graves, classificação e estado físico; há casos potencialmente indeterminados (38.297 Brasil, 2.395 RS, 418 DEL01), exigindo reconciliação com dicionário PRF. Não apresentar esses casos como comprovadamente leves.

## Próximas fases
1. Reexecutar e reconciliar ETL com fonte oficial e dicionário; verificar granularidade por id, pesid, veículos, causas e tipos. Comparar jan–out nos três anos. Validar revisões e não empilhar snapshots sobrepostos.
2. Estatística por ano, mês, dia, hora, causa principal e contribuintes, tipo de sinistro, clima, via, BR/km e municípios; comparar Brasil, RS, 13 delegacias, DEL01. Heatmaps 7×24, Pareto, hotspots agregados de segurança viária, tendências e gravidade.
3. Demanda: volume absoluto, vítimas/veículos distintos, concentração em 24h, picos e pesos exploratórios com sensibilidade. Efetivo, exposição, duração e outras demandas só se fontes abertas adequadas existirem. Não confundir frequência com risco, nem proximidade temporal com atendimentos simultâneos.
4. Previsão de ocorrência separada de gravidade condicionada: baseline histórico, Poisson/binomial negativa e modelos de árvores se adequados. Criar painel com cobertura defensável e períodos sem ocorrência; somente dados disponíveis antes do evento. Treino 2024, validação 2025, teste temporal 2026. Avaliar PR-AUC, calibração, recall@K, lift, MAE/RMSE e generalização espacial. Sem validação, manter status em pesquisa. Sem exposição, não afirmar risco individual.
5. Exportações SVG, PNG, PDF e folders verticais (1080×1350 e 1080×1920). Gráficos e materiais em toda edição, identidade ATRATOR, fonte e período explícitos, aviso de independência. Revisar precisão, legibilidade e privacidade; não usar brasões nem alegações causais não demonstradas. Gerar automaticamente a partir das tabelas.
6. Dashboard filtros e exportação, relatório técnico-científico, boletim executivo, slides, testes e atualização recorrente por snapshot. Preservar edições anteriores e atualizar changelog.

## Handoff Codex
Leia este arquivo e documentação canônica existente. Trabalhe na branch feat/vetor-viario; não alterar módulos existentes sem necessidade. Execute npm test, npm run typecheck, npm run build, testes Python e verificação visual. Não faça merge ou deploy antes de validar fonte, agregados e testes. Finalize em etapas com checkpoints e commits pequenos. Dados brutos devem ser obtidos localmente do portal oficial e conferidos, sem commit. Evite reconstruir a plataforma.

## Preditor experimental — rodada 2
O modelo está implementado como função local TypeScript com 28 coeficientes por área, 15 áreas (Brasil, RS, DEL01–13). Base primária datatran por ocorrência, três arquivos, hashes registrados no JSON. O script predict.py regenera os coeficientes e métricas: seleção de alpha por deviance em 2025, teste congelado em 2026, depois reajuste final; não selecionar modelo usando o teste. Teste de 1216 janelas de 6h; ganho MAE Brasil 34,82%, RS 6,41%, DEL01 0,61%. DEL02 e DEL03 têm deviance pior que a referência; informar resultados negativos. A data só seleciona o dia da semana, não condições meteorológicas ou de tráfego. Não apresentar como probabilidade calibrada nem como ferramenta de despacho. O script foi executado no ambiente de análise; a validação completa React/CI permanece pendente. Reconciliar o módulo estatístico com datatran e as duas modalidades por pessoa. Ampliar histórico com fontes oficiais antes de novos modelos; validar volume de tráfego do DNIT/ANTT e dados de previsão meteorológica sem misturar cobertura. Não incorporar dados externos sem fonte e licença/reutilização verificadas.

## Diretriz visual permanente
Cards de funcionalidades na home e em /features usam símbolos vetoriais simples e semanticamente associados à função, sem fotografias genéricas de colisões, cenas fictícias ou imagens decorativas. Ícones grafite/bronze, legíveis no celular. Preserve o hero e a marca ATRATOR e os guias técnicos existentes. A divulgação estatística continua usando gráficos baseados em dados reais e folders, com fontes e período.
