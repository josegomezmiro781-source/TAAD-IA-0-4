"""
test_export_guard.py
Pruebas unitarias para export_guard.py (Python 3 puro).
"""

import csv
import json
from pathlib import Path
import tempfile
import unittest
from export_guard import exportar_csv, exportar_json, reportes_a_json
from pipeline_guard import ReportePipeline


class TestExportGuard(unittest.TestCase):
    def setUp(self):
        self.reportes = [
            ReportePipeline(5.0, 'OK', 'OK', False, 0, True, 'OK'),
            ReportePipeline(10.0, 'PROTEGIDO', 'PROTEGIDO', True, 2, False, 'TIPO_INVALIDO'),
        ]

    def test_json_y_archivo(self):
        raw = reportes_a_json(self.reportes)
        datos = json.loads(raw)
        self.assertEqual(len(datos), 2)
        self.assertEqual(datos[1]['motivo_esquema'], 'TIPO_INVALIDO')
        with tempfile.TemporaryDirectory() as tmp:
            ruta = exportar_json(self.reportes, Path(tmp) / 'reportes.json')
            cargado = json.loads(ruta.read_text(encoding='utf-8'))
            self.assertEqual(cargado, datos)

    def test_csv_cabecera_y_filas(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = exportar_csv(self.reportes, Path(tmp) / 'reportes.csv')
            with ruta.open('r', newline='', encoding='utf-8') as f:
                filas = list(csv.DictReader(f))
            self.assertEqual(len(filas), 2)
            self.assertEqual(filas[0]['estado_acopladix'], 'OK')
            self.assertEqual(filas[1]['rearme_pendiente'], '2')
