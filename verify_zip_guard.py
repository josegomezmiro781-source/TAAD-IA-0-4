"""verify_zip_guard.py - Verificación de integridad SHA-256 y replay de paquetes ZIP."""
import argparse
import hashlib
import json
import sys
import tempfile
import zipfile
from pathlib import Path
from replay_guard import reproducir_lote

def verificar_zip_lote(ruta_zip: str | Path, prefijo: str = 'traza') -> dict[str, object]:
    archivo = Path(ruta_zip)
    if not archivo.is_file():
        return {'ok': False, 'error': 'ZIP_NO_EXISTE', 'zip': str(archivo)}
    try:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / 'lote'
            base.mkdir()
            with zipfile.ZipFile(archivo, 'r') as zf:
                for info in zf.infolist():
                    if info.is_dir():
                        continue
                    nombre = Path(info.filename).name
                    if not nombre or nombre != info.filename:
                        return {'ok': False, 'error': 'RUTA_INVALIDA_EN_ZIP', 'zip': str(archivo)}
                    (base / nombre).write_bytes(zf.read(info.filename))
            manifiesto = base / 'sha256.json'
            if not manifiesto.exists():
                return {'ok': False, 'error': 'FALTA_MANIFIESTO', 'zip': str(archivo)}
            esperados = json.loads(manifiesto.read_text(encoding='utf-8'))
            actuales = {
                p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                for p in sorted(base.iterdir())
                if p.is_file() and p.name != 'sha256.json'
            }
            if actuales != esperados:
                return {'ok': False, 'error': 'HASH_NO_COINCIDE', 'zip': str(archivo)}
            valido, resumen = reproducir_lote(base, prefijo=prefijo)
            if not valido:
                return {'ok': False, 'error': 'REPLAY_INVALIDO', 'zip': str(archivo), 'ciclos': resumen.total_ciclos}
            return {'ok': True, 'zip': str(archivo), 'ciclos': resumen.total_ciclos}
    except (zipfile.BadZipFile, json.JSONDecodeError, OSError, TypeError, ValueError) as exc:
        return {'ok': False, 'error': type(exc).__name__, 'zip': str(archivo)}

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Verifica integridad SHA-256 y replay de un ZIP.')
    parser.add_argument('ruta_zip', help='Ruta del archivo ZIP a verificar')
    parser.add_argument('--prefijo', default='traza', help='Prefijo de archivos (por defecto: traza)')
    parser.add_argument('--json', action='store_true', dest='como_json', help='Imprime el resultado en JSON')
    args = parser.parse_args(argv)
    res = verificar_zip_lote(args.ruta_zip, prefijo=args.prefijo)
    if args.como_json:
        print(json.dumps(res, ensure_ascii=False))
    else:
        estado = 'OK' if res['ok'] else 'FALLO'
        print(f"{estado}: {res.get('error', res['zip'])}")
    return 0 if res['ok'] else 1

if __name__ == '__main__':
    sys.exit(main())
