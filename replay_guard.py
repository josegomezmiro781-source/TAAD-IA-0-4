"""replay_guard.py - Reproducción determinista de trazas JSON (Python 3 puro)."""
import argparse
import json
import sys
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

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Verifica lotes auditados de trazas JSON.')
    parser.add_argument('directorios', nargs='+', help='Directorios de lotes a verificar')
    parser.add_argument('--prefijo', default='traza', help='Prefijo de archivos (por defecto: traza)')
    parser.add_argument('--json', action='store_true', dest='como_json', help='Imprime el resultado en JSON')
    args = parser.parse_args(argv)
    resultados = verificar_lotes(args.directorios, prefijo=args.prefijo)
    todo_ok = all(resultados.values())
    if args.como_json:
        print(json.dumps({'ok': todo_ok, 'lotes': resultados}, ensure_ascii=False))
    else:
        for ruta, ok in resultados.items():
            print(f"{'OK' if ok else 'FALLO'}: {ruta}")
    return 0 if todo_ok else 1

if __name__ == '__main__':
    sys.exit(main())
