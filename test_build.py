import csv
import sqlite3
import tempfile
import unittest
from build import ROOT, build, validate


class Checks(unittest.TestCase):
    def test_snapshot(self):
        with tempfile.TemporaryDirectory() as folder:
            path = folder + '/demo.sqlite'
            build(path)
            db = sqlite3.connect(path)
            try:
                for key, expected in [('001',(None,40)),('002',(None,0)),('004',(168.56,None)),('008',(182.31,None))]:
                    self.assertEqual(db.execute('SELECT download_mbps,loss_pct FROM history WHERE id=?',(key,)).fetchone(),expected)
                self.assertEqual(db.execute('PRAGMA integrity_check').fetchone()[0],'ok')
            finally:
                db.close()

    def test_invalid(self):
        with (ROOT/'data/measurements.csv').open() as f:
            row = next(csv.DictReader(f))
        for bad in [dict(sent='0'),dict(lost='6'),dict(download='1',unit='MB'),dict(latency_ms='nan'),dict(availability_pct='101',window='日'),dict(date='2026-02-29')]:
            with self.assertRaises(ValueError):
                validate('measurements',dict(row,**bad))

    def test_free_node_trials(self):
        with tempfile.TemporaryDirectory() as folder:
            path = folder + '/demo.sqlite'
            build(path)
            db = sqlite3.connect(path)
            try:
                results = db.execute("""
                    SELECT t.node, COUNT(t.elapsed_ms), COUNT(*), h.latency_ms, h.download_mbps
                    FROM https_trials t JOIN history h ON t.measurement_id = h.id
                    WHERE h.id BETWEEN '013' AND '018'
                    GROUP BY h.id, t.node, h.latency_ms, h.download_mbps ORDER BY h.id
                """).fetchall()
                self.assertEqual(results, [
                    ('SS 152', 1, 3, 1437, None), ('SS 160', 2, 3, 2141.5, None),
                    ('SS 015', 3, 3, 3141, 4.58), ('SS 014', 2, 3, 3505, 3.67),
                    ('SS 010', 1, 3, 1659, None), ('SS 011', 1, 3, 1345, None),
                ])
                rounds = db.execute("""
                    SELECT round_no, COUNT(*), COUNT(elapsed_ms) FROM https_trials
                    WHERE measurement_id BETWEEN '013' AND '018'
                    GROUP BY round_no ORDER BY round_no
                """).fetchall()
                self.assertEqual(rounds, [(1, 6, 4), (2, 6, 2), (3, 6, 4)])
            finally:
                db.close()

    def test_invalid_trial(self):
        row = dict(measurement_id='013', node='SS 152', round_no='1', outcome='通过', elapsed_ms='1437')
        for change in [dict(round_no='0'), dict(outcome='未通过'), dict(outcome='未测'),
                       dict(elapsed_ms=''), dict(elapsed_ms='-1'), dict(node='')]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                validate('https_trials', dict(row, **change))
