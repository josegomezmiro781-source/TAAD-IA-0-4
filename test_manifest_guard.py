"""
test_manifest_guard.py
Pruebas unitarias para manifest_guard.py (Python 3 puro).
"""

from pathlib import Path
import tempfile
import unittest
from manifest_guard import crear_manifiesto, verificar_manifiesto


class TestManifestGuard(unittest.TestCase):
    def test_manifiesto_valido_y_alterado(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            f1 = base / 'traza.json'
            f2 = base / 'traza.csv'
            f1.write_text('[]\n', encoding='utf-8')
            f2.write_text('valor_salida\n', encoding='utf-8')
            man = crear_manifiesto([f1, f2], base / 'manifest.json')
            self.assertTrue(verificar_manifiesto(man, base))
            f2.write_text('valor_salida\n999\n', encoding='utf-8')
            self.assertFalse(verificar_manifiesto(man, base))
