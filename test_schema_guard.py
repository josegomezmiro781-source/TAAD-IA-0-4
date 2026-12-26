"""
test_schema_guard.py
Pruebas unitarias para SchemaGuard (Python 3 puro).
"""

import unittest
from schema_guard import SchemaGuard


class TestSchemaGuard(unittest.TestCase):
    def setUp(self):
        self.guard = SchemaGuard(min_permitido=-100.0, max_permitido=100.0)

    def test_valores_validos(self):
        r = self.guard.validar(25)
        self.assertTrue(r.valido)
        self.assertEqual((r.valor, r.motivo), (25.0, 'OK'))

    def test_rechaza_bool_y_tipos(self):
        for entrada in (True, False, None, '10', [1]):
            r = self.guard.validar(entrada)
            self.assertFalse(r.valido)
            self.assertEqual(r.motivo, 'TIPO_INVALIDO')

    def test_rechaza_no_finitos_y_rangos(self):
        self.assertEqual(self.guard.validar(float('nan')).motivo, 'NO_FINITO')
        self.assertEqual(self.guard.validar(float('inf')).motivo, 'NO_FINITO')
        self.assertEqual(self.guard.validar(-101.0).motivo, 'BAJO_MINIMO')
        self.assertEqual(self.guard.validar(101.0).motivo, 'SOBRE_MAXIMO')
