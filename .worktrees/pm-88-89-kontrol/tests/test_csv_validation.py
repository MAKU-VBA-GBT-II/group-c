"""Issue #25: bozuk CSV rapor üretilmeden reddedilmeli."""
import csv
from decimal import Decimal
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class CsvValidationTests(unittest.TestCase):
    def test_generator_writes_bom_free_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'banka.csv'
            result = subprocess.run(
                [sys.executable, '-B', str(ROOT / 'src/banka_veri_uret.py'),
                 '--kayit-sayisi', '10', '--cikti', str(path)],
                cwd=tmp, capture_output=True, encoding='utf-8', errors='replace',
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(path.read_bytes().startswith(b'\xef\xbb\xbf'))
            with path.open(encoding='utf-8', newline='') as stream:
                reader = csv.DictReader(stream)
                self.assertEqual(reader.fieldnames[0], 'islem_id')
                rows = list(reader)
            self.assertEqual(len(rows), 10)
            self.assertTrue(any(any(ord(ch) > 127 for ch in row['islem_turu']) for row in rows))

    def run_analysis(self, field=None, value=None, status=None):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'data').mkdir()
            (root / 'docs').mkdir()
            with (ROOT / 'data/banka-islemleri.csv').open(encoding='utf-8-sig', newline='') as f:
                reader = csv.DictReader(f)
                fields = reader.fieldnames
                rows = list(reader)
            if field:
                rows[0][field] = value
            if status:
                rows[0]['durum'] = status
            with (root / 'data/banka-islemleri.csv').open('w', encoding='utf-8-sig', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fields)
                writer.writeheader()
                writer.writerows(rows)
            report = root / 'docs/analiz-g1.md'
            report.write_text('existing report', encoding='utf-8')
            result = subprocess.run([sys.executable, str(ROOT / 'src/dq_analiz.py')],
                                    cwd=root, capture_output=True, text=True)
            return result, report.read_text(encoding='utf-8')

    def test_real_csv_succeeds(self):
        with (ROOT / 'data/banka-islemleri.csv').open(encoding='utf-8-sig', newline='') as source:
            rows = list(csv.DictReader(source))
        amounts = [Decimal(row['tutar']) for row in rows]
        average = sum(amounts) / len(amounts)
        successful_total = sum(Decimal(row['tutar']) for row in rows if row['durum'] == 'Başarılı')

        result, report = self.run_analysis()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f'- Toplam kayıt: **{len(rows)}**', report)
        self.assertIn(f'- Sonuç: **{average:,.2f} TL**', report)
        self.assertIn(f'- Başarılı işlemlerin toplam tutarı: **{successful_total:,.2f} TL**', report)

    def test_invalid_values_preserve_report(self):
        cases = [('tarih', '2026-02-30'), ('tarih', '2026-1-1'),
                 ('tutar', 'abc'), ('tutar', 'NaN'),
                 ('islem_suresi_sn', '1.5'), ('musteri_id', 'abc'),
                 ('islem_turu', '')]
        for status in ('Başarılı', 'Başarısız', 'Beklemede'):
            for field, value in cases:
                with self.subTest(status=status, field=field, value=value):
                    result, report = self.run_analysis(field, value, status)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(field, result.stderr)
                    self.assertIn('2', result.stderr)
                    self.assertIn('data', result.stderr)
                    self.assertEqual(report, 'existing report')


if __name__ == '__main__':
    unittest.main()
