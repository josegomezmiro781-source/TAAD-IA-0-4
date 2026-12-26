"""
test_stress_pipeline.py
Pruebas de estrés deterministas e integridad de traza para TAAD-IA-0-4 (Python 3 puro).
"""

import csv
import json
from pathlib import Path
import tempfile
import unittest
from export_guard import exportar_csv, exportar_json
from pipeline_guard import PipelineGuard
from summary_guard import resumir_reportes


class TestStressPipeline(unittest.TestCase):
    def test_racha_saturacion_y_rearme_encadenado(self):
        pipe = PipelineGuard(limite_min=-50.0, limite_max=50.0, paso_max=10.0, confirmaciones_rearme=2)
        traza = []
        for _ in range(12):
            traza.append(pipe.procesar(250.0))
        traza.append(pipe.procesar(float('nan')))
        for _ in range(6):
            traza.append(pipe.procesar(10.0))
        res = resumir_reportes(traza)
        self.assertEqual(res.total_ciclos, 19)
        self.assertGreaterEqual(res.ciclos_saturados, 13)
        self.assertEqual(traza[-1].estado_acopladix, 'OK')
        self.assertEqual(traza[-1].estado_agplavix, 'OK')
        self.assertEqual(traza[-1].rearme_pendiente, 0)

    def test_ida_y_vuelta_json_csv_y_resumen(self):
        pipe = PipelineGuard()
        entradas = [4.0, 14.0, 'error_tipo', 12.0, 12.0, 12.0, 8.0]
        reportes = [pipe.procesar(x) for x in entradas]
        res = resumir_reportes(reportes)
        with tempfile.TemporaryDirectory() as tmp:
            r_json = exportar_json(reportes, Path(tmp) / 'stress.json')
            r_csv = exportar_csv(reportes, Path(tmp) / 'stress.csv')
            datos = json.loads(r_json.read_text(encoding='utf-8'))
            with r_csv.open('r', newline='', encoding='utf-8') as f:
                filas = list(csv.DictReader(f))
        self.assertEqual(len(datos), res.total_ciclos)
        self.assertEqual(len(filas), res.total_ciclos)
        self.assertEqual(sum(1 for d in datos if not d['esquema_valido']), res.esquemas_invalidos)
