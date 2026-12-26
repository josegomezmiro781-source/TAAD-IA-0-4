"""
verify_bundle.py
CLI de verificación de lotes auditados y lectura de resumen (Python 3 puro).
"""

import argparse
import json
from pathlib import Path
from bundle_guard import verificar_lote_auditado
from pipeline_guard import ReportePipeline
from summary_guard import resumir_reportes


def resumir_json_traza(ruta_json: str | Path) -> dict[str, object]:
    filas = json.loads(Path(ruta_json).read_text(encoding='utf-8'))
    reportes = [ReportePipeline(**fila) for fila in filas]
    res = resumir_reportes(reportes)
    return {
        'total_ciclos': res.total_ciclos,
        'ciclos_saturados': res.ciclos_saturados,
        'esquemas_invalidos': res.esquemas_invalidos,
        'rearme_maximo': res.rearme_maximo,
        'ultimo_valor_salida': res.ultimo_valor_salida,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description='Verifica un lote auditado de TAAD-IA-0-4.')
    parser.add_argument('directorio', type=Path, help='Directorio con manifest.json')
    parser.add_argument('--traza', type=Path, default=None, help='JSON de ReportePipeline a resumir')
    args = parser.parse_args()
    valido = verificar_lote_auditado(args.directorio)
    print(f'LOTE_VALIDO={valido}')
    if args.traza is not None and args.traza.exists():
        print('RESUMEN=' + json.dumps(resumir_json_traza(args.traza), ensure_ascii=False))
    return 0 if valido else 1


if __name__ == '__main__':
    raise SystemExit(main())
