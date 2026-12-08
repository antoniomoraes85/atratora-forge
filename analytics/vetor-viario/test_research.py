import json
from pathlib import Path
import unittest
import numpy as np
from prevention_sim import outcomes, cost

ROOT = Path(__file__).resolve().parents[2]
PUBLIC = ROOT / 'public/vetor-viario/pesquisa'


class ResearchEditionTests(unittest.TestCase):
    def test_sources_reconcile_by_hash(self):
        audit = json.loads((PUBLIC/'auditoria.json').read_text(encoding='utf8'))
        official = json.loads((PUBLIC/'fontes.json').read_text(encoding='utf8'))
        hashes = {m['sha256'] for year in official['archives'] for m in year['members']}
        self.assertEqual(hashes, {row['sha256'] for row in audit['files']})
        self.assertEqual(sum(row['rows'] for row in audit['files']),audit['audit']['rows'])
        self.assertEqual(sum(row['rejected'] for row in audit['files']),1)

    def test_no_imputed_month(self):
        data=json.loads((ROOT/'src/modules/vetor-viario/data/research-summary.json').read_text(encoding='utf8'))
        self.assertFalse(any(r['month']=='2024-06' for r in data['monthly']))
        self.assertEqual(sum(r['qty'] for r in data['monthly'] if r['month'].startswith('2025')),10204474)

    def test_simulation_has_zero_effect_control(self):
        for state in [0,1]:
            np.testing.assert_array_equal(outcomes(state,0,0),outcomes(state,1,0))
            self.assertGreater(cost(state,1),cost(state,0))
