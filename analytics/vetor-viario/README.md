# Processamento offline

Python 3.11+. Coloque os três CSVs oficiais em data/raw, sem versioná-los. `python -m pip install -r requirements.txt` e `python analyze.py --raw data/raw --out outputs`. O código inicial gera tabelas agregadas e auditoria; ainda não substitui automaticamente a edição exibida no site. Revisar antes de publicar. Veja ../../docs/VETOR_VIARIO.md.

## Edições de divulgação premium
A rotina refresh.py exige Node.js além do Python e gera, em cada snapshot novo, historical.json, edition.json e cinco SVGs em materials. PNG/PDF locais são opcionais mediante CairoSVG/Cairo (em Windows pode requerer biblioteca nativa); a interface exporta PNG sem essa dependência. Os gráficos anteriores ficam em materials-legacy apenas para referência. Não promova um snapshot sem reconciliação e revisão das fontes e dos modelos. O protocolo atual cobre 2024–2026; novos anos exigem ajuste explícito do calendário, treino e teste.
