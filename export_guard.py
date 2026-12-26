"""
export_guard.py
Exportación determinista de ReportePipeline a JSON y CSV (Python 3 puro).
"""

from dataclasses import asdict
import csv
import json
from pathlib import Path
from typing import Iterable
from pipeline_guard import ReportePipeline

CAMPOS_REPORTE = (
    'valor_salida',
    'estado_acopladix',
    'estado_agplavix',
    'saturado',
    'rearme_pendiente',
    'esquema_valido',
    'motivo_esquema',
)


def reportes_a_json(reportes: Iterable[ReportePipeline], indent: int = 2) -> str:
    filas = [asdict(r) for r in reportes]
    return json.dumps(filas, ensure_ascii=False, indent=indent)


def exportar_json(reportes: Iterable[ReportePipeline], ruta: str | Path) -> Path:
    destino = Path(ruta)
    destino.write_text(reportes_a_json(reportes) + '\n', encoding='utf-8')
    return destino


def exportar_csv(reportes: Iterable[ReportePipeline], ruta: str | Path) -> Path:
    destino = Path(ruta)
    filas = [asdict(r) for r in reportes]
    with destino.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(CAMPOS_REPORTE))
        writer.writeheader()
        for fila in filas:
            writer.writerow({k: fila.get(k) for k in CAMPOS_REPORTE})
    return destino
