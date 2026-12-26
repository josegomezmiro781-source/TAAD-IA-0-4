"""audit_report_guard.py - Informe unificado de auditoría para lotes o ZIPs."""
import argparse
import json
import sys
from pathlib import Path
from replay_guard import reproducir_lote
from verify_zip_guard import verificar_zip_lote

def auditar_objetivo(objetivo: str | Path, prefijo: str = 'traza') -> dict[str, object]:
    ruta = Path(objetivo)
    if ruta.suffix.lower() == '.zip':
        res = verificar_zip_lote(ruta, prefijo=prefijo)
        return {
            'ok': bool(res.get('ok')),
            'tipo': 'zip',
            'objetivo': str(ruta),
            'ciclos': res.get('ciclos', 0),
            'error': res.get('error'),
        }
    if not ruta.is_dir():
        return {'ok': False, 'tipo': 'lote', 'objetivo': str(ruta), 'ciclos': 0, 'error': 'NO_EXISTE'}
    try:
        valido, resumen = reproducir_lote(ruta, prefijo=prefijo)
    except Exception as exc:
        return {'ok': False, 'tipo': 'lote', 'objetivo': str(ruta), 'ciclos': 0, 'error': type(exc).__name__}
    archivos = sorted(p.name for p in ruta.iterdir() if p.is_file())
    return {
        'ok': valido,
        'tipo': 'lote',
        'objetivo': str(ruta),
        'ciclos': resumen.total_ciclos,
        'archivos': archivos,
        'error': None if valido else 'REPLAY_INVALIDO',
    }

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Genera un informe JSON de auditoría para un lote o ZIP.')
    parser.add_argument('objetivo', help='Ruta del directorio de lote o archivo ZIP')
    parser.add_argument('--prefijo', default='traza', help='Prefijo de archivos (por defecto: traza)')
    parser.add_argument('--json', action='store_true', dest='como_json', help='Imprime el informe en JSON')
    args = parser.parse_args(argv)
    info = auditar_objetivo(args.objetivo, prefijo=args.prefijo)
    if args.como_json:
        print(json.dumps(info, ensure_ascii=False))
    else:
        estado = 'OK' if info['ok'] else 'FALLO'
        print(f"{estado} [{info['tipo']}]: {info['objetivo']} ({info['ciclos']} ciclos)")
    return 0 if info['ok'] else 1

if __name__ == '__main__':
    sys.exit(main())

CAMPOS_OBLIGATORIOS_AUDITORIA = ('ok', 'objetivo', 'hallazgos')

def validar_informe_auditoria(informe: object) -> tuple[bool, list[str]]:
    if not isinstance(informe, dict):
        return False, ['informe_no_dict']
    faltantes = [c for c in CAMPOS_OBLIGATORIOS_AUDITORIA if c not in informe]
    if faltantes:
        return False, [f'falta:{c}' for c in faltantes]
    errores: list[str] = []
    if not isinstance(informe.get('ok'), bool):
        errores.append('tipo_ok_invalido')
    if not isinstance(informe.get('objetivo'), str) or not informe['objetivo'].strip():
        errores.append('objetivo_invalido')
    hallazgos = informe.get('hallazgos')
    if not isinstance(hallazgos, list):
        errores.append('hallazgos_no_lista')
    return len(errores) == 0, errores
