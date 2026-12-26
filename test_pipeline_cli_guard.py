"""test_pipeline_cli_guard.py - Pruebas unitarias para pipeline_cli_guard.py."""
import contextlib, io, json, tempfile, unittest
from pathlib import Path
from bundle_guard import exportar_lote_auditado
from pipeline_cli_guard import ejecutar_ciclo_release, main, validar_informe_ciclo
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

    def test_esquema_informe_valido_e_invalido(self):
        reportes = [ReportePipeline(5.0, 'OK', 'OK', False, 0, True, 'OK')]
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            lote = base / 'lote'
            exportar_lote_auditado(reportes, lote)
            rel_dir = base / 'releases'
            self.assertTrue(preparar_release(lote, rel_dir / 'rel_00.zip', regenerar_manifiesto=True)['ok'])
            res = ejecutar_ciclo_release(rel_dir / 'rel_00.zip', rel_dir, conservar=1, aplicar_poda=False)
            ok, errores = validar_informe_ciclo(res)
            self.assertTrue(ok, errores)
            invalido = dict(res)
            invalido.pop('poda')
            ok2, errores2 = validar_informe_ciclo(invalido)
            self.assertFalse(ok2)
            self.assertIn('falta:poda', errores2)

    def test_cli_validar_esquema(self):
        reportes = [ReportePipeline(5.0, 'OK', 'OK', False, 0, True, 'OK')]
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            lote = base / 'lote'
            exportar_lote_auditado(reportes, lote)
            rel_dir = base / 'releases'
            self.assertTrue(preparar_release(lote, rel_dir / 'rel_00.zip', regenerar_manifiesto=True)['ok'])
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = main([str(rel_dir / 'rel_00.zip'), str(rel_dir), '--conservar', '1', '--validar-esquema', '--json'])
            data = json.loads(buf.getvalue())
            self.assertEqual(rc, 0)
            self.assertTrue(data['esquema_ok'])
            self.assertEqual(data['errores_esquema'], [])
