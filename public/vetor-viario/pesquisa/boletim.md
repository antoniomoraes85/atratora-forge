# Boletim técnico de inteligência viária

Fonte: PRF. Cobertura local de janeiro de 2024 a julho de 2026, com lacuna em junho de 2024.
Linhas válidas de infrações: 25,065,921. Ato repetido ou sem identificação: 0.

## Composição das autuações

| Categoria descritiva | Quantidade | Participação |
|---|---:|---:|
| velocidade | 17575895 | 70.1% |
| não classificado | 5103340 | 20.4% |
| ultrapassagem | 632311 | 2.5% |
| documentação | 603508 | 2.4% |
| cinto | 503304 | 2.0% |
| conservação | 352294 | 1.4% |
| distração | 121397 | 0.5% |
| capacete | 104722 | 0.4% |
| cargas | 48828 | 0.2% |
| álcool | 20322 | 0.1% |

## Variação mensal em 2025

O ano completo permite comparar meses. A série curta impede atribuir a diferença a uma sazonalidade estável.

| Mês | Infrações | Sinistros | Graves ou fatais |
|---|---:|---:|---:|
| 2025-01 | 967342.0 | 5528.0 | 1505.0 |
| 2025-02 | 862435.0 | 5287.0 | 1427.0 |
| 2025-03 | 973481.0 | 5960.0 | 1632.0 |
| 2025-04 | 930973.0 | 5786.0 | 1626.0 |
| 2025-05 | 795497.0 | 6096.0 | 1820.0 |
| 2025-06 | 786429.0 | 6122.0 | 1752.0 |
| 2025-07 | 851319.0 | 6238.0 | 1821.0 |
| 2025-08 | 859619.0 | 6246.0 | 1779.0 |
| 2025-09 | 837293.0 | 6017.0 | 1694.0 |
| 2025-10 | 748769.0 | 6252.0 | 1795.0 |
| 2025-11 | 569501.0 | 6209.0 | 1763.0 |
| 2025-12 | 1021816.0 | 6788.0 | 1879.0 |

## Validação retrospectiva

MAE médio das três janelas temporais. As referências e os candidatos com todas as variáveis aparecem abaixo.

| Desfecho | Modelo | Sul fora do treino | MAE |
|---|---|---|---:|
| crashes | Binomial negativa | não | 16.368 |
| crashes | Constante UF | não | 5.977 |
| crashes | HistGradientBoosting | não | 5.718 |
| crashes | LightGBM | não | 6.218 |
| crashes | Média móvel 8 semanas | não | 5.793 |
| crashes | Poisson | não | 11.887 |
| crashes | RF | não | 5.899 |
| crashes | Sazonal UF | não | 6.201 |
| crashes | XGBoost | não | 5.851 |
| crashes | Binomial negativa | sim | 32.801 |
| crashes | Constante UF | sim | 94.948 |
| crashes | HistGradientBoosting | sim | 14.315 |
| crashes | LightGBM | sim | 14.983 |
| crashes | Média móvel 8 semanas | sim | 10.748 |
| crashes | Poisson | sim | 25.773 |
| crashes | RF | sim | 16.959 |
| crashes | Sazonal UF | sim | 94.948 |
| crashes | XGBoost | sim | 16.210 |
| serious | Binomial negativa | não | 5.492 |
| serious | Constante UF | não | 2.873 |
| serious | HistGradientBoosting | não | 2.954 |
| serious | LightGBM | não | 2.987 |
| serious | Média móvel 8 semanas | não | 2.912 |
| serious | Poisson | não | 4.313 |
| serious | RF | não | 2.958 |
| serious | Sazonal UF | não | 2.973 |
| serious | XGBoost | não | 2.946 |
| serious | Binomial negativa | sim | 10.715 |
| serious | Constante UF | sim | 21.986 |
| serious | HistGradientBoosting | sim | 6.596 |
| serious | LightGBM | sim | 7.869 |
| serious | Média móvel 8 semanas | sim | 5.438 |
| serious | Poisson | sim | 6.840 |
| serious | RF | sim | 9.061 |
| serious | Sazonal UF | sim | 21.986 |
| serious | XGBoost | sim | 8.831 |

## Limitações

Registros absolutos dependem da fiscalização e da exposição ao tráfego. A atribuição das infrações à DEL01-RS requer circunscrição oficial vigente.
O experimento usa datas de ocorrência. A disponibilidade das revisões na data da previsão permanece desconhecida.
