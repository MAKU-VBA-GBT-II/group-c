"""PM teslim kontrolü yalnızca kaydın geçici kopyalarını değiştirir."""
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from tests.teslim_kontrol import dogrula


class TeslimTest(unittest.TestCase):
    def setUp(self):
        kaynak = Path(__file__).resolve().parents[1] / "runs/20261222T200813406161Z-72d5b1ab"
        gecici = TemporaryDirectory()
        self.addCleanup(gecici.cleanup)
        self.klasor = shutil.copytree(kaynak, Path(gecici.name) / kaynak.name)

    def test_tam_rapor(self):
        self.assertEqual(sum(dogrula(self.klasor).values()), 505)

    def test_dosya_degisti(self):
        with (self.klasor / "ajan2-t0.json").open("ab") as dosya:
            dosya.write(b" ")
        with self.assertRaisesRegex(ValueError, "ajan2-t0"):
            dogrula(self.klasor)

    def test_denetim_kapali(self):
        yol = self.klasor / "oturum.jsonl"
        satirlar = yol.read_text(encoding="utf8").splitlines()
        ilk = json.loads(satirlar[0])
        ilk["tam_hesaplama_denetimi"] = False
        satirlar[0] = json.dumps(ilk)
        yol.write_text("\n".join(satirlar), encoding="utf8")
        with self.assertRaisesRegex(ValueError, "tam hesaplama"):
            dogrula(self.klasor)
