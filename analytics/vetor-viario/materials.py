"""Gerar peças para revisão a partir da saída de analyze.py."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def generate(audit, dest):
    data = json.loads(audit.read_text(encoding='utf-8'))
    dates = data['audit']
    start = min(f['date_min'][:10] for f in dates)
    end = max(f['date_max'][:10] for f in dates)
    period = f'{start} a {end}'
    rows = sorted(data['ranking'].items(), key=lambda row: -row[1]['all'])
    dest.mkdir(parents=True, exist_ok=False)
    for name, height in [('ranking', 1080), ('folder-feed', 1350), ('folder-story', 1920)]:
        fig = plt.figure(figsize=(10.8, height / 100), dpi=100, facecolor='#ffffff')
        fig.text(.08, .94, 'ATRATOR   /   VETOR VIÁRIO', color='#805924', fontsize=17)
        fig.text(.08, .88, 'Sinistros registrados no RS', fontsize=30, weight='bold')
        fig.text(.08, .83, period, fontsize=17)
        ax = fig.add_axes([.21, .19, .62, .59])
        bars = ax.barh([k for k, _ in rows], [v['all'] for _, v in rows], color='#425a6b')
        ax.bar_label(bars, padding=5)
        ax.invert_yaxis()
        ax.set_xlabel('Ocorrências distintas')
        ax.spines[['top', 'right', 'left']].set_visible(False)
        fig.text(.08, .075, 'Fonte: dados abertos da PRF • Edição para revisão', fontsize=13)
        fig.text(.08, .045, 'Análise independente • Sem chancela institucional', fontsize=13)
        for extension in ('png', 'svg', 'pdf'):
            fig.savefig(dest / f'{name}.{extension}')
        plt.close(fig)
    lines = ['# Boletim de sinistros registrados', '', period, '',
             '| Área | Ocorrências | Graves ou fatais | Gravidade indeterminada |',
             '|---|---:|---:|---:|']
    for area, values in data['scopes'].items():
        lines.append(f"| {area} | {values['all']} | {values['serious']} | {values['indeterminate']} |")
    lines += ['', 'Fonte: dados abertos da PRF. Edição preliminar e independente.',
              'Contagens absolutas. A cobertura de 2026 termina na data indicada.']
    (dest / 'boletim.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--audit', type=Path, required=True)
    parser.add_argument('--dest', type=Path, required=True)
    args = parser.parse_args()
    generate(args.audit, args.dest)
