"""
test_acopladix_guard.py
Pruebas unitarias para AcopladixGuard (Python 3 puro, sin dependencias externas).
"""

import unittest
from acopladix_guard import AcopladixGuard


class TestAcopladixGuard(unittest.TestCase):
    def setUp(self):
        self.guard = AcopladixGuard(
            limite_min=-50.0,
            limite_max=50.0,
            paso_max=10.0,
            confirmaciones_rearme=2,
        )

    def test_paso_y_limites(self):
        r1 = self.guard.estabilizar(5.0)
        self.assertEqual((r1.valor_salida, r1.estado), (5.0, "OK"))

        r2 = self.guard.estabilizar(25.0)
        self.assertEqual((r2.valor_salida, r2.estado), (15.0, "ESTABILIZADO"))

        r3 = self.guard.estabilizar(80.0)
        self.assertEqual((r3.valor_salida, r3.estado), (25.0, "ESTABILIZADO"))

    def test_nan_e_infinito_activan_protegido_y_rearme(self):
        self.guard.estabilizar(10.0)

        for invalido in (float("nan"), float("inf"), float("-inf")):
            r = self.guard.estabilizar(invalido)
            self.assertEqual(r.estado, "PROTEGIDO")
            self.assertTrue(r.saturado)
            self.assertEqual(r.valor_salida, 10.0)
            self.assertEqual(r.ciclos_restantes_rearme, 2)

            c1 = self.guard.estabilizar(10.0)
            self.assertEqual((c1.estado, c1.ciclos_restantes_rearme), ("REARMANDO", 1))

            c2 = self.guard.estabilizar(10.0)
            self.assertEqual((c2.estado, c2.ciclos_restantes_rearme), ("REARMANDO", 0))

            ok = self.guard.estabilizar(10.0)
            self.assertEqual(ok.estado, "OK")

    def test_forzar_rearme_manual(self):
        self.guard.estabilizar(10.0)
        self.guard.forzar_rearme()

        r1 = self.guard.estabilizar(10.0)
        self.assertEqual((r1.estado, r1.ciclos_restantes_rearme), ("REARMANDO", 1))

        r2 = self.guard.estabilizar(10.0)
        self.assertEqual((r2.estado, r2.ciclos_restantes_rearme), ("REARMANDO", 0))

        r3 = self.guard.estabilizar(10.0)
        self.assertEqual(r3.estado, "OK")
