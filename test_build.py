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
