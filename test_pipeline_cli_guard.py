"""test_pipeline_cli_guard.py - Pruebas unitarias para pipeline_cli_guard.py."""
import contextlib, io, json, tempfile, unittest
from pathlib import Path
from bundle_guard import exportar_lote_auditado
from pipeline_cli_guard import ejecutar_ciclo_release, main
from pipeline_guard import ReportePipeline
from release_guard import preparar_release

class TestPipelineCliGuard(unittest.TestCase):
    def test_ciclo_completo_y_cli_json(self):
        reportes = [ReportePipeline(5.0, 'OK', 'OK', False, 0, True, 'OK')]
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            lote = base / 'lote'
            exportar_lote_auditado(reportes, lote)
            rel_dir = base / 'releases'
            for i in range(3):
                ok = preparar_release(lote, rel_dir / f'rel_{i:02d}.zip', regenerar_manifiesto=True)['ok']
                self.assertTrue(ok)
            res = ejecutar_ciclo_release(rel_dir / 'rel_02.zip', rel_dir, conservar=2, aplicar_poda=False)
            self.assertTrue(res['ok'])
            self.assertEqual(res['etapa'], 'completado')
            self.assertEqual(res['poda']['eliminados'], ['rel_00.zip'])
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = main([str(rel_dir / 'rel_02.zip'), str(rel_dir), '--conservar', '2', '--json'])
            data = json.loads(buf.getvalue())
            self.assertEqual(rc, 0)
            self.assertTrue(data['ok'])
