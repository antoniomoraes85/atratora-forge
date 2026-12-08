"""Preparar edição para revisão, preservando bases locais e edições anteriores."""
import argparse
import json
import tempfile
import subprocess
from pathlib import Path

from analyze import run as analyze
from materials import generate
from historical import run as historical
from predict import run as predict
from reconcile import reconcile
from segments import run as segments
from snapshot import snapshot


def prepare(local, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        raise FileExistsError(dest)
    with tempfile.TemporaryDirectory(dir=dest.parent) as work:
        edition = Path(work) / 'edition'
        raw = edition / 'raw'
        snapshot(local, raw)
        tables = edition / 'tables'
        analyze(raw, tables)
        comparisons = reconcile(raw)
        (edition / 'reconciliation.json').write_text(json.dumps(comparisons, indent=2), encoding='utf-8')
        predict(raw, edition / 'predictor.json')
        (edition / 'segments.json').write_text(json.dumps(segments(raw), indent=2), encoding='utf-8')
        historical(raw, edition / 'historical.json')
        audit = json.loads((tables / 'audit.json').read_text(encoding='utf-8'))
        summary = dict(scopes=audit['scopes'], ranking=audit['ranking'],
                       period_start=min(f['date_min'][:10] for f in audit['audit']),
                       period_end=max(f['date_max'][:10] for f in audit['audit']))
        (edition / 'edition.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
        generate(tables / 'audit.json', edition / 'materials-legacy')
        generator = Path(__file__).resolve().with_name('materials-premium.mjs')
        subprocess.run(['node', str(generator), str(edition / 'edition.json'), str(edition / 'historical.json'),
                        str(edition / 'predictor.json'), str(edition / 'materials')], check=True)
        # CairoSVG is optional on Windows. The published browser also exports SVG to PNG.
        try:
            import cairosvg
        except (ImportError, OSError):
            print('SVG premium pronto. Para PNG/PDF local, instale CairoSVG/Cairo ou use a exportação do painel.')
        else:
            for piece in (edition / 'materials').glob('*.svg'):
                cairosvg.svg2png(url=str(piece), write_to=str(piece.with_suffix('.png')))
                cairosvg.svg2pdf(url=str(piece), write_to=str(piece.with_suffix('.pdf')))
        (edition / 'materials' / 'boletim.md').write_text((edition / 'materials-legacy' / 'boletim.md').read_text(encoding='utf-8'), encoding='utf-8')
        edition.rename(dest)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--local', required=True, type=Path)
    parser.add_argument('--dest', required=True, type=Path)
    args = parser.parse_args()
    prepare(args.local, args.dest)
