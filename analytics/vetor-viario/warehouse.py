"""Ingestão local por arquivo de origem. Apenas o manifesto e indicadores agregados são públicos."""
import argparse
import hashlib
import json
from pathlib import Path
import duckdb
import pyarrow as pa
import pyarrow.csv as csv
import pyarrow.parquet as pq
from infractions_pilot import ID, DATE, UF, CODE, DESC, Q

COLUMNS = [ID, DATE, UF, CODE, DESC, Q, 'Enquadramento da Infração', 'Hora Infração',
           'Município', 'BR Infração', 'Km Infração']
NAMES = ['auto', 'date_raw', 'uf_raw', 'code', 'description', 'qty_raw', 'legal',
         'hour_raw', 'city_raw', 'br_raw', 'km_raw']


def ingest(root, out):
    out.mkdir(parents=True, exist_ok=True)
    db = duckdb.connect()
    audit = []
    for path in sorted(root.glob('ajustados_*/*.csv')):
        with path.open('rb') as source:
            digest = hashlib.file_digest(source, 'sha256').hexdigest()
        folder = out / path.parent.name
        folder.mkdir(exist_ok=True)
        target = folder / (digest + '.parquet')
        rejects = target.with_suffix('.rejects')
        rejected = 0
        def invalid_row(row):
            nonlocal rejected
            rejected += 1
            return 'skip'
        if not target.exists():
            reader = csv.open_csv(path, read_options=csv.ReadOptions(encoding='latin1', block_size=8<<20),
                parse_options=csv.ParseOptions(delimiter=';', newlines_in_values=True, invalid_row_handler=invalid_row),
                convert_options=csv.ConvertOptions(include_columns=COLUMNS, column_types={k:pa.string() for k in COLUMNS}))
            writer = None
            try:
                for batch in reader:
                    raw = pa.Table.from_batches([batch]).rename_columns(NAMES)
                    table = db.sql("""select md5(nullif(trim(auto),'')) as fingerprint,
                        try_cast(date_raw as date) as day, upper(trim(uf_raw)) as uf, trim(code) as code,
                        description, legal, try_cast(qty_raw as integer) as qty,
                        try_cast(hour_raw as integer) as hour, upper(trim(city_raw)) as city,
                        try_cast(br_raw as integer) as br, try_cast(replace(km_raw,',','.') as double) as km
                        from raw""").to_arrow_table()
                    if writer is None:
                        writer = pq.ParquetWriter(target.with_suffix('.tmp'), table.schema, compression='zstd')
                    writer.write_table(table)
            finally:
                if writer:
                    writer.close()
            rejects.write_text(str(rejected), encoding='ascii')
            target.with_suffix('.tmp').replace(target)
        audit.append(dict(file=path.name, sha256=digest, rejected=int(rejects.read_text()) if rejects.exists() else 0, rows=pq.read_metadata(target).num_rows))
        print(path.name, audit[-1]['rows'], flush=True)
    (out/'manifest.json').write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding='utf8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    ingest(args.root, args.out)
