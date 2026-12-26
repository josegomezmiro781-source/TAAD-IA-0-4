"""test_audit_report_guard.py - Pruebas unitarias para audit_report_guard.py."""
import contextlib, io, json, tempfile, unittest
from pathlib import Path
from audit_report_guard import auditar_objetivo, main
from bundle_guard import exportar_lote_auditado
from pipeline_guard import ReportePipeline
from release_guard import preparar_release

class TestAuditReportGuard(unittest.TestCase):
    def test_lote_y_zip_en_informe(self):
        reportes = [ReportePipeline(5.0, 'OK', 'OK', False, 0, True, 'OK')]
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / 'lote'
            exportar_lote_auditado(reportes, base)
            zip_ok = Path(tmp) / 'ok.zip'
            preparar_release(base, zip_ok, regenerar_manifiesto=True)
            info_lote = auditar_objetivo(base)
            self.assertTrue(info_lote['ok'])
            self.assertEqual(info_lote['tipo'], 'lote')
            self.assertIn('traza.json', info_lote['archivos'])
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = main(['--json', str(zip_ok)])
            data = json.loads(buf.getvalue())
            self.assertEqual(rc, 0)
            self.assertEqual(data['tipo'], 'zip')
            self.assertEqual(data['ciclos'], 1)
