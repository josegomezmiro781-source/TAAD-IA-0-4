"""
test_pipeline_guard.py
Pruebas unitarias para PipelineGuard (Python 3 puro).
"""

import unittest
from pipeline_guard import PipelineGuard


class TestPipelineGuard(unittest.TestCase):
    def setUp(self):
        self.pipe = PipelineGuard(limite_min=-50.0, limite_max=50.0, paso_max=10.0, confirmaciones_rearme=2)

    def test_flujo_nominal_y_paso(self):
        r1 = self.pipe.procesar(5.0)
        self.assertEqual((r1.valor_salida, r1.estado_agplavix), (5.0, 'OK'))
        r2 = self.pipe.procesar(30.0)
        self.assertEqual((r2.valor_salida, r2.estado_acopladix, r2.estado_agplavix), (15.0, 'ESTABILIZADO', 'OK'))

    def test_nan_dispara_proteccion_combinada(self):
        self.pipe.procesar(10.0)
        r = self.pipe.procesar(float('nan'))
        self.assertTrue(r.saturado)
        self.assertEqual(r.estado_agplavix, 'PROTEGIDO')
        self.assertEqual(r.valor_salida, 10.0)

    def test_esquema_invalido_en_pipeline(self):
        self.pipe.procesar(12.0)
        r = self.pipe.procesar('fuera_de_tipo')
        self.assertFalse(r.esquema_valido)
        self.assertEqual(r.motivo_esquema, 'TIPO_INVALIDO')
        self.assertTrue(r.saturado)
        self.assertEqual(r.estado_agplavix, 'PROTEGIDO')
        self.assertEqual(r.valor_salida, 10.0)
