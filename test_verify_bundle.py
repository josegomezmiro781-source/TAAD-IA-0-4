"""
test_verify_bundle.py
Pruebas unitarias para verify_bundle.py (Python 3 puro).
"""

from pathlib import Path
import tempfile
import unittest
from bundle_guard import exportar_lote_auditado
from pipeline_guard import ReportePipeline
from verify_bundle import resumir_json_traza


class TestVerifyBundle(unittest.TestCase):
    def test_resumen_desde_json_exportado(self):
        reportes = [
            ReportePipeline(5.0, 'OK', 'OK', False, 0, True, 'OK'),
            ReportePipeline(10.0, 'PROTEGIDO', 'PROTEGIDO', True, 2, False, 'TIPO_INVALIDO'),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / 'lote'
            exportar_lote_auditado(reportes, base)
            res = resumir_json_traza(base / 'traza.json')
            self.assertEqual(res['total_ciclos'], 2)
            self.assertEqual(res['ciclos_saturados'], 1)
            self.assertEqual(res['esquemas_invalidos'], 1)
            self.assertEqual(res['rearme_maximo'], 2)
