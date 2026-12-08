# Resultados — parâmetros e protocolo em INFRACOES.md. Três origens temporais, quatro ablações e validação geográfica. Métricas por execução em public/vetor-viario/pesquisa/modelos.csv, controle sintético em simulacao.json. Junho/julho de 2026 já consultados. Nenhum candidato promovido.

XGBoost Poisson, 60 árvores, profundidade 3, seed 42. Resultados nos 48 registros XGBoost do CSV de modelos; coluna seconds registra ajuste e avaliação. Demais resultados recuperados do checkpoint.

Simulação concluída com sementes de avaliação 42, 73, 101, treino 982, 1013 e 1041. Executar simulation_seeds.py; médias por cenário em src/modules/vetor-viario/data/sim-seeds.json. Dez temas gerados por folder_collection.py, cada um em PNG/SVG e duas proporções.

Calibração de contagens de HistGradientBoosting por quintil de previsão, nos mesmos três folds temporais. Valores observados e esperados em calibracao-contagens.csv. Teste de alteração das respostas futuras em test_research_features.py. A retomada dos novos experimentos usa hash dos atributos do painel e do código, evitando reaproveitar pontuações de outra edição.


## Cenários de calendário
Treino 2024–25, avaliação retrospectiva jan–out/2026 por janela de seis horas. Fator por classe regularizado com 56 janelas de média global. MAE base/ajuste: Brasil 3,185017/3,180677; RS 0,680701/0,679822; DEL01 0,152096/0,152508. Nenhum candidato promovido. Consulte CENARIOS.md e data/scenarios.json.
