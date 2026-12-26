"""test_ci_guard.py - Pruebas unitarias para ci_guard.py."""
import contextlib, io, json, tempfile, unittest
from pathlib import Path
from ci_guard import ejecutar_ci, main

class TestCiGuard(unittest.TestCase):
    def test_ejecuta_suite_y_detecta_residuos(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / 'test_sample_guard.py').write_text(
                'import unittest\n'
                'class T(unittest.TestCase):\n'
                '    def test_ok(self): self.assertEqual(1, 1)\n',
                encoding='utf-8',
            )
            res_ok = ejecutar_ci(base)
            self.assertTrue(res_ok['ok'])
            self.assertEqual(res_ok['pruebas'], 1)
            (base / 'conflicto.orig').write_text('x', encoding='utf-8')
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = main(['--json', str(base)])
            data = json.loads(buf.getvalue())
            self.assertEqual(rc, 1)
            self.assertFalse(data['ok'])
            self.assertEqual(data['residuos'], ['conflicto.orig'])
