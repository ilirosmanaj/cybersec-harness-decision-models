"""Regression cases for reference labels, binary forecasts and the evidence experiment."""
import csv
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from analysis import brier, ece
from decision_instance import DecisionInstance, read_jsonl, write_jsonl
from labelling import agreement_report, cohens_kappa
from pilot_evidence import ANNOTATIONS, AUDIT, cards, frozen_rows, read_lines, validate
from pilot_report import report

CODE = Path(__file__).resolve().parent


def sample():
    return DecisionInstance('item', 'DP-2', 'predicate', 'record', 'criterion',
                            {'true': 'yes', 'false': 'no'})


class Statistics(unittest.TestCase):
    def test_confident_correct_false(self):
        r = sample()
        r.gold = 'false'
        r.arm_outputs['forecast'] = {'choice': None, 'probabilities': {'true': 0.1}}
        self.assertAlmostEqual(brier([r], 'forecast'), 0.01)
        self.assertAlmostEqual(ece([r], 'forecast'), 0.1)
        r.arm_outputs['forecast']['probabilities']['true'] = 0
        self.assertEqual(brier([r], 'forecast'), 0)
        self.assertEqual(ece([r], 'forecast'), 0)

    def test_multiclass_brier(self):
        r = sample()
        r.kind, r.options, r.gold = 'choice', {'a':'A', 'b':'B', 'c':'C'}, 'b'
        r.arm_outputs['forecast'] = {'choice':'b', 'probabilities':{'a':0.1, 'b':0.8, 'c':0.1}}
        self.assertAlmostEqual(brier([r], 'forecast'), 0.06)

    def test_constant_raters(self):
        self.assertIsNone(cohens_kappa(['a', 'a'], ['a', 'a']))
        self.assertEqual(cohens_kappa(['a','b'], ['a','b']), 1)
        r = sample()
        r.labels = {'a':'true', 'b':'true'}
        self.assertIsNone(agreement_report([r])['pairwise_kappa']['a~b'])


class Ingestion(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.src = self.dir / 'input.jsonl'
        self.out = self.dir / 'result.jsonl'
        write_jsonl(self.src, [sample()])

    def answers(self, name, value):
        path = self.dir / (name + '.csv')
        with path.open('w', newline='') as f:
            csv.writer(f).writerows([['instance_id','choice'], ['item',value]])
        return path

    def ingest(self, *args):
        subprocess.run([sys.executable, CODE/'ingest_labels.py', self.src, *args, '--out', self.out],
                       check=True, capture_output=True)
        return read_jsonl(self.out)[0]

    def test_one_label_and_adjudicator_cannot_create_gold(self):
        a = self.answers('answers-a', 'true')
        b = self.answers('answers-b', '')
        self.assertIsNone(self.ingest(a, b, '--adjudicator', self.answers('judge','false')).gold)
        self.assertIsNone(self.ingest(a, a).gold)

    def test_consensus_and_unresolved_disagreement(self):
        a = self.answers('answers-a', 'false')
        b = self.answers('answers-b', 'false')
        self.assertEqual(self.ingest(a, b).gold, 'false')
        self.answers('answers-b', 'true')
        self.assertIsNone(self.ingest(a, b).gold)

    def test_synthetic_adjudication_persists_into_report(self):
        result = self.ingest(self.answers('answers-a','true'), self.answers('answers-b','false'),
                             '--adjudicator', self.answers('SYNTHETIC-judge','false'))
        self.assertTrue(result.synthetic_labels)
        self.assertEqual(result.gold, 'false')
        report = subprocess.check_output([sys.executable, CODE/'run_analysis.py', self.out], text=True)
        self.assertIn('SYNTHETIC LABELS', report)

    def test_reviewer_cannot_adjudicate_own_disagreement(self):
        with self.assertRaises(subprocess.CalledProcessError):
            self.ingest(self.answers('answers-a','true'), self.answers('answers-b','false'),
                        '--adjudicator', self.answers('adjudication-a','true'))


class Evidence(unittest.TestCase):
    def test_paired_material_and_empty_snapshot(self):
        material = cards(frozen_rows())
        self.assertEqual(len(material), 65)
        for (iid, view), card in material.items():
            self.assertEqual(set(card), {'criterion', 'evidence'})
            if view == 'excerpt':
                fuller = material[iid, 'fuller']
                self.assertEqual(card['criterion'], fuller['criterion'])
                self.assertEqual(card['evidence']['excerpt'], fuller['evidence']['excerpt'])
                self.assertGreater(len(fuller['evidence']), 1)
        self.assertEqual(sum(set(c['evidence']) == {'inventory'} for c in material.values()), 4)

    def test_saved_report_regenerates(self):
        self.assertEqual(report(ANNOTATIONS, AUDIT / 'judge-checks.jsonl'), (AUDIT / 'RESULTS.md').read_text())

    def test_judgment_change_without_new_response_is_detected(self):
        entry = next(r for r in read_lines(ANNOTATIONS) if r['view'] == 'excerpt')
        card = cards(frozen_rows())[entry['instance_id'], entry['view']]
        entry['assessment'] = 'supports' if entry['assessment'] != 'supports' else 'insufficient'
        with self.assertRaises(ValueError):
            validate(entry, card)


if __name__ == '__main__':
    unittest.main()
