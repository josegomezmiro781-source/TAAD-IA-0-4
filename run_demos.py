"""
run_demos.py
Runner unificado de demos CLI para TAAD-IA-0-4 (Python 3 puro).
"""

import argparse
from pathlib import Path
import subprocess
import sys
from export_guard import exportar_csv, exportar_json
from pipeline_guard import PipelineGuard

DEMOS = ('demo_agplavix.py', 'demo_pipeline.py')


def ejecutar_demos(base_dir: Path | None = None) -> list[tuple[str, int]]:
    raiz = Path(base_dir) if base_dir is not None else Path(__file__).resolve().parent
    resultados: list[tuple[str, int]] = []
    for nombre in DEMOS:
        ruta = raiz / nombre
        if not ruta.exists():
            resultados.append((nombre, 2))
            continue
        proc = subprocess.run([sys.executable, str(ruta)], capture_output=True, text=True)
        print(f'=== {nombre} (RC={proc.returncode}) ===')
        salida = (proc.stdout or proc.stderr).strip()
        if salida:
            print(salida)
        resultados.append((nombre, proc.returncode))
    return resultados


def exportar_traza_demo(salida_json: Path | None = None, salida_csv: Path | None = None) -> None:
    pipe = PipelineGuard()
    entradas = [5.0, 30.0, 80.0, float('nan'), 20.0, 20.0, 20.0, 15.0]
    reportes = [pipe.procesar(x) for x in entradas]
    if salida_json is not None:
        exportar_json(reportes, salida_json)
    if salida_csv is not None:
        exportar_csv(reportes, salida_csv)


def main() -> int:
    parser = argparse.ArgumentParser(description='Ejecuta las demos CLI de TAAD-IA-0-4.')
    parser.add_argument('--json', type=Path, default=None, help='Exporta traza base a JSON')
    parser.add_argument('--csv', type=Path, default=None, help='Exporta traza base a CSV')
    args = parser.parse_args()
    resultados = ejecutar_demos()
    if args.json is not None or args.csv is not None:
        exportar_traza_demo(args.json, args.csv)
    return 0 if all(rc == 0 for _, rc in resultados) else 1


if __name__ == '__main__':
    raise SystemExit(main())
