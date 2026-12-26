"""test_hash_guard.py - Pruebas unitarias para hash_guard.py."""
from pathlib import Path
import tempfile, unittest
from hash_guard import generar_manifiesto_sha256, verificar_manifiesto_sha256

class TestHashGuard(unittest.TestCase):
    def test_manifiesto_valido_y_alterado(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / 'lote'
            base.mkdir()
            (base / 'traza.json').write_text('[]', encoding='utf-8')
            (base / 'traza.csv').write_text('a,b\n', encoding='utf-8')
            generar_manifiesto_sha256(base)
            self.assertTrue(verificar_manifiesto_sha256(base))
            (base / 'traza.csv').write_text('alterado\n', encoding='utf-8')
            self.assertFalse(verificar_manifiesto_sha256(base))
