"""
test_bundle_guard.py
Pruebas unitarias para bundle_guard.py (Python 3 puro).
"""

from pathlib import Path
import tempfile
import unittest
from bundle_guard import exportar_lote_auditado, verificar_lote_auditado
from pipeline_guard import ReportePipeline


class TestBundleGuard(unittest.TestCase):
    def test_lote_exportado_y_verificado(self):
        reportes = [
            ReportePipeline(5.0, 'OK', 'OK', False, 0, True, 'OK'),
            ReportePipeline(10.0, 'PROTEGIDO', 'PROTEGIDO', True, 2, False, 'TIPO_INVALIDO'),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / 'lote'
            man = exportar_lote_auditado(reportes, base)
            self.assertTrue(man.exists())
            self.assertTrue(verificar_lote_auditado(base))
            (base / 'traza.csv').write_text('corrupto\n', encoding='utf-8')
            self.assertFalse(verificar_lote_auditado(base))
