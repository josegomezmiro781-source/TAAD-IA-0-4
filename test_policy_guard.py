"""
test_policy_guard.py
Pruebas unitarias para policy_guard.py (Python 3 puro).
"""

import unittest
from policy_guard import POLITICAS, crear_pipeline_desde_politica


class TestPolicyGuard(unittest.TestCase):
    def test_perfiles_disponibles(self):
        for clave in ('ESTRICTO', 'ESTANDAR', 'TOLERANTE'):
            self.assertIn(clave, POLITICAS)
            pipe = crear_pipeline_desde_politica(clave.lower())
            rep = pipe.procesar(1.0)
            self.assertTrue(rep.esquema_valido)

    def test_politica_desconocida(self):
        with self.assertRaises(KeyError):
            crear_pipeline_desde_politica('INEXISTENTE')
