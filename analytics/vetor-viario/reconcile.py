"""Confrontar as três granularidades por ocorrência. A saída contém apenas totais."""
import argparse
import json
from pathlib import Path

import pandas as pd


def reconcile(raw):
    result = {}
    for year in range(2024, 2027):
        metrics = ['id', 'mortos', 'feridos_graves']
        def read(name, columns):
            data = pd.read_csv(raw / name, sep=';', encoding='latin1', usecols=columns)
            if data.id.isna().any() or (name.startswith('datatran') and data[metrics].isna().any().any()):
                raise ValueError(f'{name}: chave ou contagem ausente')
            return data
        occurrences = read(f'datatran{year}.csv', metrics).set_index('id', verify_integrity=True)
        target = occurrences.gt(0).any(axis=1)
        modalities = {}
        for suffix in ['', '_todas_causas_tipos']:
            name = f'acidentes{year}{suffix}.csv'
            data = read(name, metrics + ['estado_fisico', 'classificacao_acidente'])
            serious = (data.mortos.gt(0) | data.feridos_graves.gt(0) |
                       data.estado_fisico.isin(['Óbito', 'Lesões Graves']) |
                       data.classificacao_acidente.eq('Com Vítimas Fatais'))
            flag = serious.groupby(data.id).any()
            common = flag.index.intersection(target.index)
            modalities[name] = dict(rows=len(data), occurrences=len(flag),
                                    missing_counts=int(data[metrics[1:]].isna().any(axis=1).sum()),
                                    missing_ids=len(target.index.difference(flag.index)),
                                    extra_ids=len(flag.index.difference(target.index)),
                                    serious_mismatches=int((flag.loc[common] != target.loc[common]).sum()))
        result[year] = modalities
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    args.out.write_text(json.dumps(reconcile(args.raw), indent=2), encoding='utf-8')
