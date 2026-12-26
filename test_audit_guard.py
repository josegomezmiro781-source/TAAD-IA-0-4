"""
test_audit_guard.py
Pruebas unitarias para audit_guard.py (Python 3 puro).
"""

from pathlib import Path
import tempfile
import unittest
from audit_guard import calcular_sha256, verificar_sha256


class TestAuditGuard(unittest.TestCase):
    def test_sha256_y_verificacion(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / 'traza.json'
            ruta.write_text('[{"ok": true}]\n', encoding='utf-8')
            digest = calcular_sha256(ruta)
            self.assertEqual(len(digest), 64)
            self.assertTrue(verificar_sha256(ruta, digest))
            ruta.write_text('[{"ok": false}]\n', encoding='utf-8')
            self.assertFalse(verificar_sha256(ruta, digest))
