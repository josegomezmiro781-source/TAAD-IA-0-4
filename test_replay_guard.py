"""test_replay_guard.py - Pruebas unitarias para replay_guard.py."""
from pathlib import Path
import tempfile, unittest
from bundle_guard import exportar_lote_auditado
from pipeline_guard import ReportePipeline
from replay_guard import cargar_traza_json, main, reproducir_lote, verificar_lotes

class TestReplayGuard(unittest.TestCase):
    def test_reproducir_lote_valido_y_alterado(self):
        reportes = [
            ReportePipeline(5.0, 'OK', 'OK', False, 0, True, 'OK'),
            ReportePipeline(10.0, 'PROTEGIDO', 'PROTEGIDO', True, 2, False, 'TIPO_INVALIDO'),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / 'lote'
            exportar_lote_auditado(reportes, base)
            self.assertEqual(len(cargar_traza_json(base / 'traza.json')), 2)
            valido, res = reproducir_lote(base)
            self.assertTrue(valido)
            self.assertEqual(res.total_ciclos, 2)
            (base / 'traza.csv').write_text('corrupto\n', encoding='utf-8')
            self.assertFalse(reproducir_lote(base)[0])

    def test_verificar_lotes_mixtos(self):
        reportes = [ReportePipeline(5.0, 'OK', 'OK', False, 0, True, 'OK')]
        with tempfile.TemporaryDirectory() as tmp:
            ok_dir = Path(tmp) / 'lote_ok'
            bad_dir = Path(tmp) / 'lote_bad'
            exportar_lote_auditado(reportes, ok_dir)
            exportar_lote_auditado(reportes, bad_dir)
            (bad_dir / 'traza.json').write_text('[]', encoding='utf-8')
            res = verificar_lotes([ok_dir, bad_dir])
            self.assertTrue(res[str(ok_dir)])
            self.assertFalse(res[str(bad_dir)])

    def test_cli_main_codigos_salida(self):
        reportes = [ReportePipeline(5.0, 'OK', 'OK', False, 0, True, 'OK')]
        with tempfile.TemporaryDirectory() as tmp:
            ok_dir = Path(tmp) / 'lote_ok'
            bad_dir = Path(tmp) / 'lote_bad'
            exportar_lote_auditado(reportes, ok_dir)
            exportar_lote_auditado(reportes, bad_dir)
            (bad_dir / 'traza.csv').write_text('corrupto\n', encoding='utf-8')
            self.assertEqual(main([str(ok_dir)]), 0)
            self.assertEqual(main([str(ok_dir), str(bad_dir)]), 1)
