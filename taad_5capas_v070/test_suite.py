import unittest

try:
    from .adaptador_freno_v070 import AdaptadorFrenoTAAD
    from .taad_capas_v070 import PipelineCincoCapasTAAD
    from .taad_nucleo_v070 import NucleoTAAD
except ImportError:
    from adaptador_freno_v070 import AdaptadorFrenoTAAD
    from taad_capas_v070 import PipelineCincoCapasTAAD
    from taad_nucleo_v070 import NucleoTAAD


class TestCarpetaLimpia(unittest.TestCase):
    def test_pipeline_y_freno(self):
        n = NucleoTAAD()
        af = AdaptadorFrenoTAAD(nucleo=n, retardo_pasos=1, ruido_std=0.0)
        f, st = af.paso_frenado(0.9)
        self.assertEqual(st.regimen, "normal")
        self.assertGreaterEqual(f, 0.0)
        pipe = PipelineCincoCapasTAAD(retardo_pasos=0, ruido_std=0.0)
        out = pipe.paso({"cmd": 1.0, "freno": 0.5, "vel_rel": 0.0})
        self.assertTrue(all(out.capas_ok))


if __name__ == "__main__":
    unittest.main(verbosity=2)
