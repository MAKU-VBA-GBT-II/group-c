import io
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import baslat
from src.acp_kurulum import node_arsivi, node_indir


class NodeIndirmeTest(unittest.TestCase):
    def test_kismi_indirme_bastan_yazilir(self):
        class Kesilen(io.BytesIO):
            def read(self, boyut):
                if self.tell():
                    raise TimeoutError
                return super().read(boyut)

        with tempfile.TemporaryDirectory() as dizin, patch("src.acp_kurulum.urlopen") as ac:
            hedef = Path(dizin) / "node.zip"
            ac.side_effect = [Kesilen(b"eski-veri"), io.BytesIO(b"yeni")]
            node_indir("https://nodejs.org/test", hedef)
            self.assertEqual(hedef.read_bytes(), b"yeni")
            self.assertEqual(ac.call_count, 2)

    def test_ikinci_zaman_asiminda_durur(self):
        with patch("src.acp_kurulum.urlopen", side_effect=TimeoutError) as ac:
            with self.assertRaises(TimeoutError):
                node_indir("https://nodejs.org/test", Path("node.zip"))
            self.assertEqual(ac.call_count, 2)


class PipKurulumTest(unittest.TestCase):
    def test_ensurepip_olmadan_dogrulanmis_paketle_kurulur(self):
        veri = b"ornek paket"
        paket = {"filename": "pip-25.2-py3-none-any.whl",
                 "url": "https://files.pythonhosted.org/pip.whl",
                 "digests": {"sha256": hashlib.sha256(veri).hexdigest()}}
        yanitlar = [io.BytesIO(json.dumps({"urls": [paket]}).encode()), io.BytesIO(veri)]
        eksik = subprocess.CompletedProcess([], 1)
        with (
            tempfile.TemporaryDirectory() as dizin,
            patch.object(baslat, "ORTAM", Path(dizin)),
            patch.object(baslat, "urlopen", side_effect=yanitlar),
            patch.object(baslat, "python_calistir",
                         side_effect=[eksik, eksik, subprocess.CompletedProcess([], 0)]) as python,
        ):
            baslat.pip_hazirla({})
        self.assertIn("--require-virtualenv", python.call_args.args[3])
        self.assertTrue(python.call_args.kwargs["check"])


class ACPKurulumTest(unittest.TestCase):
    def test_node_arsivi_platform_ve_mimariye_gore_secilir(self):
        for sistem, mimari, son in (
            ("Windows", "AMD64", "-win-x64.zip"),
            ("Windows", "ARM64", "-win-arm64.zip"),
            ("Darwin", "arm64", "-darwin-arm64.tar.gz"),
            ("Darwin", "x86_64", "-darwin-x64.tar.gz"),
            ("Linux", "aarch64", "-linux-arm64.tar.gz"),
            ("Linux", "x86_64", "-linux-x64.tar.gz"),
        ):
            with self.subTest(sistem=sistem, mimari=mimari):
                self.assertTrue(node_arsivi(sistem, mimari)[1].endswith(son))

    def test_desteklenmeyen_mimari_acik_hata_verir(self):
        with self.assertRaisesRegex(ValueError, "ARM64"):
            node_arsivi("Linux", "i386")


class ChromiumKurulumTest(unittest.TestCase):
    def sonuc(self, kod=0, stderr=b""):
        return subprocess.CompletedProcess([], kod, b"", stderr)

    def test_linux_eksik_paketleri_acik_onay_ve_sudo_ile_kurar(self):
        with (
            patch.object(baslat.sys, "platform", "linux"),
            patch.object(baslat.os, "geteuid", return_value=1000, create=True),
            patch.object(baslat.shutil, "which", return_value="/usr/bin/sudo"),
            patch.object(baslat.sys, "stdin", io.StringIO()) as stdin,
            patch.object(stdin, "isatty", return_value=True),
            patch("builtins.input", return_value="e") as onay,
            patch.object(baslat.subprocess, "run", return_value=self.sonuc()) as sudo,
            patch.object(baslat, "python_calistir", side_effect=[
                self.sonuc(1), self.sonuc(1), self.sonuc(), self.sonuc(),
            ]) as python,
        ):
            baslat.chromium_dogrula({})
        onay.assert_called_once()
        sudo.assert_called_once_with(["/usr/bin/sudo", "-v"], env={}, timeout=90)
        self.assertIn("--dry-run", python.call_args_list[1].args)
        self.assertEqual(python.call_args_list[2].args[3:], ("playwright", "install-deps", "chromium"))
        self.assertEqual(python.call_args_list[-1].args[-1], baslat.TARAYICI_KONTROLU)

    def test_linux_otomatik_izin_yoksa_paketleri_degistirmez(self):
        with (
            patch.object(baslat.sys, "platform", "linux"),
            patch.object(baslat.sys, "stdin", io.StringIO()),
            patch.object(baslat, "python_calistir", side_effect=[
                self.sonuc(1, b"Missing libraries:"), self.sonuc(),
            ]) as python,
        ):
            with self.assertRaisesRegex(ValueError, "onaylanmadı"):
                baslat.chromium_dogrula({})
        python.assert_called_once()

    def test_ci_linux_sudo_parola_istemeden_dogrulanir(self):
        ortam = {"GRUP_C_LINUX_DEPS_ONAY": "1"}
        with (
            patch.object(baslat.sys, "platform", "linux"),
            patch.object(baslat.os, "geteuid", return_value=1000, create=True),
            patch.object(baslat.shutil, "which", return_value="/usr/bin/sudo"),
            patch.object(baslat.subprocess, "run", return_value=self.sonuc(1)) as sudo,
            patch.object(baslat, "python_calistir",
                         return_value=self.sonuc(1, b"Missing libraries:")) as python,
        ):
            with self.assertRaisesRegex(ValueError, "sudo yetkisi"):
                baslat.chromium_dogrula(ortam)
        sudo.assert_called_once_with(["/usr/bin/sudo", "-n", "-v"], env=ortam, timeout=90)
        python.assert_called_once()

    def test_linux_disinda_sistem_paketi_kontrolu_yapilmaz(self):
        for platform in ("win32", "darwin"):
            with self.subTest(platform=platform), patch.object(baslat.sys, "platform", platform):
                with patch.object(baslat, "python_calistir") as python:
                    baslat.chromium_dogrula({})
                python.assert_called_once_with({}, "-I", "-c", baslat.TARAYICI_KONTROLU, check=True)
