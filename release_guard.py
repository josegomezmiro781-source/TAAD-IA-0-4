"""release_guard.py - Verificación de lote, integridad SHA-256 y empaquetado ZIP."""
import argparse
import json
import sys
from pathlib import Path
from replay_guard import reproducir_lote
from zip_guard import empaquetar_lote_zip

def preparar_release(
    directorio: str | Path,
    zip_salida: str | Path,
    prefijo: str = 'traza',
    regenerar_manifiesto: bool = False,
) -> dict[str, object]:
    base = Path(directorio)
    valido, resumen = reproducir_lote(base, prefijo=prefijo)
    if not valido:
        return {'ok': False, 'error': 'LOTE_INVALIDO', 'lote': str(base), 'ciclos': resumen.total_ciclos}
    try:
        archivo_zip = empaquetar_lote_zip(base, zip_salida, regenerar_manifiesto=regenerar_manifiesto)
    except ValueError as exc:
        return {'ok': False, 'error': str(exc), 'lote': str(base), 'ciclos': resumen.total_ciclos}
    return {
        'ok': True,
        'lote': str(base),
        'zip': str(archivo_zip),
        'ciclos': resumen.total_ciclos,
    }

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Verifica y empaqueta un lote auditado en ZIP.')
    parser.add_argument('directorio', help='Directorio del lote auditado')
    parser.add_argument('zip_salida', help='Ruta del archivo ZIP de salida')
    parser.add_argument('--prefijo', default='traza', help='Prefijo de archivos (por defecto: traza)')
    parser.add_argument('--regenerar-manifiesto', action='store_true', help='Regenera sha256.json antes de empaquetar')
    parser.add_argument('--json', action='store_true', dest='como_json', help='Imprime el resultado en JSON')
    args = parser.parse_args(argv)
    resultado = preparar_release(
        args.directorio,
        args.zip_salida,
        prefijo=args.prefijo,
        regenerar_manifiesto=args.regenerar_manifiesto,
    )
    if args.como_json:
        print(json.dumps(resultado, ensure_ascii=False))
    else:
        estado = 'OK' if resultado['ok'] else 'FALLO'
        print(f"{estado}: {resultado.get('zip', resultado.get('error'))}")
    return 0 if resultado['ok'] else 1

if __name__ == '__main__':
    sys.exit(main())
