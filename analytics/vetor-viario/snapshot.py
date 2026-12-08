"""Baixar uma edição em diretório novo e comparar o conteúdo dos nove CSVs."""
import argparse
import hashlib
import json
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZipFile
import re

import requests
from lxml import html

PORTAL = 'https://www.gov.br/prf/pt-br/acesso-a-informacao/dados-abertos/dados-abertos-da-prf'


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def snapshot(local, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        raise FileExistsError(destination)
    manifest = []
    page = requests.get(PORTAL, timeout=60)
    page.raise_for_status()
    with tempfile.TemporaryDirectory(dir=destination.parent) as work:
        stage = Path(work) / 'edition'
        stage.mkdir()
        for row in html.fromstring(page.content).xpath('//tr[td]'):
            label = ' '.join(row[0].text_content().split())
            year = re.search(r'Documento CSV de Acidentes (202[456]) ', label)
            if not year:
                continue
            year = year[1]
            suffix = '_todas_causas_tipos' if 'Todas as causas' in label else ''
            prefix = 'acidentes' if 'pessoa' in label else 'datatran'
            name = f'{prefix}{year}{suffix}.csv'
            link, = row.xpath('.//a[normalize-space(.)]/@href')
            file_id = re.fullmatch(r'https://drive\.google\.com/file/d/([\w-]+)/view.*', link)[1]
            url = f'https://drive.usercontent.google.com/download?id={file_id}&export=download&confirm=t'
            archive = Path(work) / 'source.zip'
            with requests.get(url, stream=True, timeout=90) as response:
                response.raise_for_status()
                with archive.open('wb') as output:
                    for chunk in response.iter_content(1024 * 1024):
                        output.write(chunk)
            with ZipFile(archive) as z:
                member, = [item for item in z.namelist() if Path(item).name.casefold() == name.casefold()]
                with z.open(member) as src, (stage / name).open('xb') as dst:
                    shutil.copyfileobj(src, dst)
            official = sha(stage / name)
            supplied = sha(local / name)
            manifest.append(dict(file=name, reference=link, download=url, official_sha256=official,
                                 local_sha256=supplied, match=official == supplied))
            print(name, official == supplied, flush=True)
        if len(manifest) != 9:
            raise ValueError('Catálogo incompleto')
        record = dict(portal=PORTAL, retrieved_utc=datetime.now(timezone.utc).isoformat(),
                      reuse='Portal PRF: uso, reuso e redistribuição livres.', files=manifest)
        (stage / 'manifest.json').write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding='utf-8')
        stage.rename(destination)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--local', type=Path, required=True)
    parser.add_argument('--dest', type=Path, required=True)
    args = parser.parse_args()
    snapshot(args.local, args.dest)
