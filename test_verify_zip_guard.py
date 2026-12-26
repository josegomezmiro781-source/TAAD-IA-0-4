"""test_verify_zip_guard.py - Pruebas unitarias para verify_zip_guard.py."""
import contextlib, io, json, tempfile, unittest, zipfile
from pathlib import Path
from bundle_guard import exportar_lote_auditado
from pipeline_guard import ReportePipeline
from release_guard import preparar_release
from verify_zip_guard import main, verificar_zip_lote

class TestVerifyZipGuard(unittest.TestCase):
    def test_zip_valido_y_alterado(self):
        reportes = [ReportePipeline(5.0, 'OK', 'OK', False, 0, True, 'OK')]
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / 'lote'
            exportar_lote_auditado(reportes, base)
            zip_ok = Path(tmp) / 'ok.zip'
            self.assertTrue(preparar_release(base, zip_ok, regenerar_manifiesto=True)['ok'])
            res_ok = verificar_zip_lote(zip_ok)
            self.assertTrue(res_ok['ok'])
            self.assertEqual(res_ok['ciclos'], 1)
            zip_bad = Path(tmp) / 'bad.zip'
            with zipfile.ZipFile(zip_ok, 'r') as zin, zipfile.ZipFile(zip_bad, 'w') as zout:
                for item in zin.infolist():
                    data = zin.read(item.filename)
                    if item.filename == 'traza.csv':
                        data = b'alterado\n'
                    zout.writestr(item, data)
            res_bad = verificar_zip_lote(zip_bad)
            self.assertFalse(res_bad['ok'])
            self.assertEqual(res_bad['error'], 'HASH_NO_COINCIDE')

    def test_cli_json(self):
        reportes = [ReportePipeline(5.0, 'OK', 'OK', False, 0, True, 'OK')]
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / 'lote'
            exportar_lote_auditado(reportes, base)
            zip_ok = Path(tmp) / 'ok.zip'
            preparar_release(base, zip_ok, regenerar_manifiesto=True)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = main(['--json', str(zip_ok)])
            data = json.loads(buf.getvalue())
            self.assertEqual(rc, 0)
            self.assertTrue(data['ok'])
