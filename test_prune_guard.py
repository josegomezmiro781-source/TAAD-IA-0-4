"""test_prune_guard.py - Pruebas unitarias para prune_guard.py."""
import contextlib, io, json, tempfile, unittest, zipfile
from pathlib import Path
from bundle_guard import exportar_lote_auditado
from pipeline_guard import ReportePipeline
from prune_guard import main, podar_releases
from release_guard import preparar_release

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

    def test_verificar_antes_de_podar_omite_zip_alterado(self):
        reportes = [ReportePipeline(5.0, 'OK', 'OK', False, 0, True, 'OK')]
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            lote = tmp_path / 'lote'
            exportar_lote_auditado(reportes, lote)
            rel_dir = tmp_path / 'releases'
            zip_ok = rel_dir / 'rel_00.zip'
            zip_keep = rel_dir / 'rel_01.zip'
            self.assertTrue(preparar_release(lote, zip_ok, regenerar_manifiesto=True)['ok'])
            self.assertTrue(preparar_release(lote, zip_keep, regenerar_manifiesto=True)['ok'])
            zip_bad = rel_dir / 'rel_00_bad.zip'
            with zipfile.ZipFile(zip_ok, 'r') as zin, zipfile.ZipFile(zip_bad, 'w') as zout:
                for item in zin.infolist():
                    data = zin.read(item.filename)
                    if item.filename == 'traza.csv':
                        data = b'alterado\n'
                    zout.writestr(item, data)
            zip_ok.unlink()
            res = podar_releases(rel_dir, conservar=1, aplicar=True, verificar_integridad=True)
            self.assertTrue(res['ok'])
            self.assertEqual(res['conservados'], ['rel_01.zip'])
            self.assertEqual(res['eliminados'], [])
            self.assertEqual(len(res['omitidos']), 1)
            self.assertEqual(res['omitidos'][0]['archivo'], 'rel_00_bad.zip')
            self.assertTrue(zip_bad.exists())
