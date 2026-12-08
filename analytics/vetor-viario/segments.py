"""Experimento offline em trechos de 50 km do RS com suporte observado em 2024."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from predict import fit, panel, pred, score

# Feriados nacionais do calendário federal de 2024–26. Datas móveis da Paixão de Cristo.
FIXED = {'01-01', '04-21', '05-01', '09-07', '10-12', '11-02', '11-15', '11-20', '12-25'}
FRIDAYS = {'2024-03-29', '2025-04-18', '2026-04-03'}


def calendar(p):
    return p.assign(quarter=p.date.dt.quarter,
                    holiday=p.date.dt.strftime('%m-%d').isin(FIXED) |
                            p.date.dt.strftime('%Y-%m-%d').isin(FRIDAYS))


def estimate(train, target, strength):
    rates = fit(train, 64)
    base = pred(target, rates)
    if strength == 0:
        return base
    fitted = train.assign(expected=pred(train, rates))
    for key in ['quarter', 'holiday']:
        totals = fitted.groupby(key)[['y', 'expected']].sum()
        factor = (totals.y + strength) / (totals.expected + strength)
        fitted['expected'] *= fitted[key].map(factor)
        base = base * target[key].map(factor).to_numpy()
    return base


def run(raw):
    cols = 'id data_inversa horario uf br km mortos feridos_graves'.split()
    frames = [pd.read_csv(raw / f'datatran{year}.csv', sep=';', encoding='latin1', usecols=cols)
              for year in range(2024, 2027)]
    all_rows = pd.concat(frames)
    if all_rows.id.isna().any() or all_rows.id.duplicated().any():
        raise ValueError('Identificadores incompletos ou duplicados')
    all_rows['date'] = pd.to_datetime(all_rows.data_inversa)
    cutoff = all_rows.date.max()
    dates = pd.date_range('2024-01-01', cutoff)
    if cutoff.year != 2026 or not dates.isin(all_rows.date).all():
        raise ValueError('Revisar cobertura da edição')
    rs = all_rows.loc[all_rows.uf.eq('RS')].copy()
    rs['km'] = pd.to_numeric(rs.km.astype(str).str.replace(',', '.'), errors='coerce')
    rs['slot'] = pd.to_numeric(rs.horario.str[:2]) // 6
    if rs[['mortos', 'feridos_graves']].isna().any().any() or not rs.slot.isin(range(4)).all():
        raise ValueError('Desfecho ou horário inválido')
    rs['serious'] = rs.mortos.gt(0) | rs.feridos_graves.gt(0)
    eligible = rs.br.notna() & rs.km.ge(0)
    groups = rs[eligible].groupby(['br', rs.km.floordiv(50)])
    splits = [[], [], []]
    for _, region in groups:
        if region.date.dt.year.eq(2024).sum() < 50:
            continue
        for pos, year in enumerate(range(2024, 2027)):
            end = min(pd.Timestamp(year, 12, 31), cutoff)
            splits[pos].append(calendar(panel(region, f'{year}-01-01', end)))
    train, valid, test = splits
    if not train:
        raise ValueError('Sem segmentos elegíveis')
    def evaluate(training, testing, strength):
        actual = pd.concat(testing)
        forecasts = np.concatenate([estimate(a, b, strength) for a, b in zip(training, testing)])
        return score(actual, forecasts)
    # 0 mantém o perfil semanal do segmento; seleção exclusivamente em 2025.
    candidates = {s: evaluate(train, valid, s) for s in (0, 4, 16, 64)}
    selected = min(candidates, key=lambda s: candidates[s]['mean_poisson_deviance'])
    combined = [pd.concat(pair) for pair in zip(train, valid)]
    return dict(segments=len(train), km_per_segment=50, min_occurrences_train=50,
                cutoff=str(cutoff.date()), excluded_missing_location=int((~eligible).sum()),
                test_events=int(pd.concat(test).y.sum()), test_windows=len(pd.concat(test)),
                validation=candidates, selected=selected, weekly=evaluate(combined, test, 0),
                candidate=evaluate(combined, test, selected))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    args.out.write_text(json.dumps(run(args.raw), indent=2), encoding='utf-8')
