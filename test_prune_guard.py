"""test_prune_guard.py - Pruebas unitarias para prune_guard.py."""
import contextlib, io, json, tempfile, unittest
from pathlib import Path
from prune_guard import main, podar_releases

class TestPruneGuard(unittest.TestCase):
    def test_simulacion_y_borrado(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            for i in range(5):
                (base / f'rel_{i:02d}.zip').write_bytes(b'PK')
            sim = podar_releases(base, conservar=2, aplicar=False)
            self.assertTrue(sim['ok'])
            self.assertEqual(sim['conservados'], ['rel_03.zip', 'rel_04.zip'])
            self.assertEqual(sim['eliminados'], ['rel_00.zip', 'rel_01.zip', 'rel_02.zip'])
            self.assertEqual(len(list(base.glob('*.zip'))), 5)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = main(['--conservar', '2', '--aplicar', '--json', str(base)])
            data = json.loads(buf.getvalue())
            self.assertEqual(rc, 0)
            self.assertTrue(data['aplicado'])
            self.assertEqual([p.name for p in sorted(base.glob('*.zip'))], ['rel_03.zip', 'rel_04.zip'])
