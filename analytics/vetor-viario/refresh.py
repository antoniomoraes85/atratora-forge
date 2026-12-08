"""Preparar edição para revisão, preservando bases locais e edições anteriores."""
import argparse
import json
import tempfile
from pathlib import Path

from analyze import run as analyze
from materials import generate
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
        generate(tables / 'audit.json', edition / 'materials')
        edition.rename(dest)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--local', required=True, type=Path)
    parser.add_argument('--dest', required=True, type=Path)
    args = parser.parse_args()
    prepare(args.local, args.dest)
