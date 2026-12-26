"""
test_run_demos.py
Pruebas unitarias para run_demos.py (Python 3 puro).
"""

import csv
import json
from pathlib import Path
import tempfile
import unittest
from run_demos import DEMOS, ejecutar_demos, exportar_traza_demo

REPO_DIR = Path(__file__).resolve().parent


class TestRunDemos(unittest.TestCase):
    def test_demos_existen_y_devuelven_cero(self):
        resultados = ejecutar_demos(REPO_DIR)
        self.assertEqual([n for n, _ in resultados], list(DEMOS))
        self.assertTrue(all(rc == 0 for _, rc in resultados), resultados)

    def test_exporta_traza_json_y_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            r_json = Path(tmp) / "traza.json"
            r_csv = Path(tmp) / "traza.csv"
            exportar_traza_demo(r_json, r_csv)
            datos = json.loads(r_json.read_text(encoding="utf-8"))
            self.assertEqual(len(datos), 8)
            with r_csv.open("r", newline="", encoding="utf-8") as f:
                filas = list(csv.DictReader(f))
            self.assertEqual(len(filas), 8)
