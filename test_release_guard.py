"""test_release_guard.py - Pruebas unitarias para release_guard.py."""
import contextlib, io, json, tempfile, unittest, zipfile
from pathlib import Path
from bundle_guard import exportar_lote_auditado
from hash_guard import generar_manifiesto_sha256
from pipeline_guard import ReportePipeline
from release_guard import main, preparar_release

class TestReleaseGuard(unittest.TestCase):
    def test_preparar_release_valido_y_rechazo_por_hash(self):
        reportes = [ReportePipeline(5.0, 'OK', 'OK', False, 0, True, 'OK')]
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / 'lote'
            exportar_lote_auditado(reportes, base)
            generar_manifiesto_sha256(base)
            zip_ok = Path(tmp) / 'out' / 'lote.zip'
            res = preparar_release(base, zip_ok)
            self.assertTrue(res['ok'])
            self.assertTrue(zip_ok.exists())
            with zipfile.ZipFile(zip_ok, 'r') as zf:
                self.assertIn('sha256.json', zf.namelist())
            (base / 'traza.csv').write_text('alterado\n', encoding='utf-8')
            res_bad = preparar_release(base, Path(tmp) / 'out' / 'bad.zip')
            self.assertFalse(res_bad['ok'])

    def test_cli_json(self):
        reportes = [ReportePipeline(5.0, 'OK', 'OK', False, 0, True, 'OK')]
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / 'lote'
            exportar_lote_auditado(reportes, base)
            zip_out = Path(tmp) / 'release.zip'
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = main(['--regenerar-manifiesto', '--json', str(base), str(zip_out)])
            data = json.loads(buf.getvalue())
            self.assertEqual(rc, 0)
            self.assertTrue(data['ok'])
