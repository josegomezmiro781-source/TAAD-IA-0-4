"""test_zip_guard.py - Pruebas unitarias para zip_guard.py."""
from pathlib import Path
import tempfile, unittest, zipfile
from zip_guard import empaquetar_lote_zip

class TestZipGuard(unittest.TestCase):
    def test_empaquetar_valido_y_rechazar_alterado(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / 'lote'
            base.mkdir()
            (base / 'traza.json').write_text('[]', encoding='utf-8')
            out_zip = Path(tmp) / 'out' / 'lote.zip'
            empaquetar_lote_zip(base, out_zip, regenerar_manifiesto=True)
            with zipfile.ZipFile(out_zip, 'r') as zf:
                self.assertIn('sha256.json', zf.namelist())
                self.assertIn('traza.json', zf.namelist())
            (base / 'traza.json').write_text('[1]', encoding='utf-8')
            with self.assertRaises(ValueError):
                empaquetar_lote_zip(base, out_zip, regenerar_manifiesto=False)
