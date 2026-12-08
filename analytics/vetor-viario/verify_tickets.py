"""Compara membros CSV dos ZIPs do catálogo PRF por hash, independentemente do nome."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import re
import tempfile
from pathlib import Path
from zipfile import ZipFile, BadZipFile
import requests
from lxml import html
from snapshot import PORTAL


def verify(manifest):
    local=json.loads(manifest.read_text(encoding='utf8'))
    hashes={x['sha256']:x['file'] for x in local}
    catalog=requests.get(PORTAL,timeout=45)
    catalog.raise_for_status()
    rows=[]
    for tr in html.fromstring(catalog.content).xpath('//tr[td]'):
        match=re.search(r'Documento CSV de multas (202[456])',tr[0].text_content())
        if not match:
            continue
        link,=tr.xpath('.//a[normalize-space(.)]/@href')
        file_id=re.search(r'/d/([\w-]+)',link)[1]
        result=dict(year=match[1],reference=link,members=[])
        try:
            with tempfile.TemporaryFile() as tmp, requests.get('https://drive.usercontent.google.com/download',
                    params=dict(id=file_id,export='download',confirm='t'),timeout=90,stream=True) as resp:
                resp.raise_for_status()
                for chunk in resp.iter_content(1<<20):
                    tmp.write(chunk)
                with ZipFile(tmp) as archive:
                    for member in archive.infolist():
                        if member.filename.lower().endswith('.csv'):
                            with archive.open(member) as f:
                                sha=hashlib.file_digest(f,'sha256').hexdigest()
                            result['members'].append(dict(member=member.filename,sha256=sha,local=hashes.get(sha)))
        except (BadZipFile, OSError, ValueError, requests.RequestException) as e:
            result['error']=type(e).__name__
        rows.append(result)
        print(match[1],len(result['members']),flush=True)
    return dict(catalog=PORTAL,retrieved=datetime.now(timezone.utc).isoformat(),archives=rows)


if __name__=='__main__':

    p=argparse.ArgumentParser()
    p.add_argument('--manifest',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    args.out.write_text(json.dumps(verify(args.manifest),ensure_ascii=False,indent=2),encoding='utf8')
