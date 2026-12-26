"""
bundle_guard.py
Empaquetado determinista de trazas JSON, CSV y manifiesto SHA-256 (Python 3 puro).
"""

from pathlib import Path
from typing import Iterable
from export_guard import exportar_csv, exportar_json
from manifest_guard import crear_manifiesto, verificar_manifiesto
from pipeline_guard import ReportePipeline


def exportar_lote_auditado(
    reportes: Iterable[ReportePipeline],
    directorio: str | Path,
    prefijo: str = 'traza',
) -> Path:
    destino = Path(directorio)
    destino.mkdir(parents=True, exist_ok=True)
    r_json = exportar_json(reportes, destino / f'{prefijo}.json')
    r_csv = exportar_csv(reportes, destino / f'{prefijo}.csv')
    return crear_manifiesto([r_json, r_csv], destino / 'manifest.json')


def verificar_lote_auditado(directorio: str | Path) -> bool:
    base = Path(directorio)
    man = base / 'manifest.json'
    if not man.exists():
        return False
    return verificar_manifiesto(man, base)
