"""replay_guard.py - Reproducción determinista de trazas JSON (Python 3 puro)."""
import json
from pathlib import Path
from bundle_guard import verificar_lote_auditado
from pipeline_guard import ReportePipeline
from summary_guard import ResumenPipeline, resumir_reportes

def cargar_traza_json(ruta_json: str | Path) -> list[ReportePipeline]:
    filas = json.loads(Path(ruta_json).read_text(encoding='utf-8'))
    return [ReportePipeline(**fila) for fila in filas]

def reproducir_lote(directorio: str | Path, prefijo: str = 'traza') -> tuple[bool, ResumenPipeline]:
    base = Path(directorio)
    valido = verificar_lote_auditado(base)
    traza = cargar_traza_json(base / f'{prefijo}.json')
    return valido, resumir_reportes(traza)

def verificar_lotes(directorios: list[str | Path], prefijo: str = 'traza') -> dict[str, bool]:
    resultados: dict[str, bool] = {}
    for d in directorios:
        base = Path(d)
        try:
            valido, _ = reproducir_lote(base, prefijo=prefijo)
        except Exception:
            valido = False
        resultados[str(base)] = valido
    return resultados
