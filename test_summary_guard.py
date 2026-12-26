"""
test_summary_guard.py
Pruebas unitarias para summary_guard.py (Python 3 puro).
"""

import unittest
from pipeline_guard import ReportePipeline
from summary_guard import resumir_reportes


class TestSummaryGuard(unittest.TestCase):
    def test_vacio(self):
        res = resumir_reportes([])
        self.assertEqual(res.total_ciclos, 0)
        self.assertIsNone(res.ultimo_valor_salida)
        self.assertEqual(res.conteo_estados_agplavix, {})

    def test_secuencia_mixta(self):
        reportes = [
            ReportePipeline(5.0, 'OK', 'OK', False, 0, True, 'OK'),
            ReportePipeline(10.0, 'PROTEGIDO', 'PROTEGIDO', True, 2, False, 'TIPO_INVALIDO'),
            ReportePipeline(10.0, 'REARMANDO', 'REARMANDO', False, 1, True, 'OK'),
        ]
        res = resumir_reportes(reportes)
        self.assertEqual(res.total_ciclos, 3)
        self.assertEqual(res.ciclos_saturados, 1)
        self.assertEqual(res.esquemas_invalidos, 1)
        self.assertEqual(res.rearme_maximo, 2)
        self.assertEqual(res.ultimo_valor_salida, 10.0)
        self.assertEqual(res.conteo_estados_agplavix['PROTEGIDO'], 1)
