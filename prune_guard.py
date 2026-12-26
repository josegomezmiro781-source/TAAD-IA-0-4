"""prune_guard.py - Retención y poda controlada de paquetes ZIP auditados."""
import argparse
import json
import sys
from pathlib import Path

def podar_releases(directorio: str | Path, conservar: int = 3, aplicar: bool = False) -> dict[str, object]:
    base = Path(directorio)
    if conservar < 0:
        raise ValueError('conservar debe ser mayor o igual que 0')
    if not base.is_dir():
        return {'ok': False, 'error': 'NO_EXISTE', 'directorio': str(base), 'conservados': [], 'eliminados': []}
    zips = sorted([p for p in base.iterdir() if p.is_file() and p.suffix.lower() == '.zip'], key=lambda p: p.name)
    conservados = zips[-conservar:] if conservar > 0 else []
    candidatos = zips[:-conservar] if conservar > 0 else zips
    eliminados: list[str] = []
    for p in candidatos:
        if aplicar:
            p.unlink()
        eliminados.append(p.name)
    return {
        'ok': True,
        'aplicado': aplicar,
        'directorio': str(base),
        'conservados': [p.name for p in conservados],
        'eliminados': eliminados,
    }

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Conserva los últimos N ZIPs de release y lista o poda el resto.')
    parser.add_argument('directorio', help='Directorio con paquetes ZIP')
    parser.add_argument('--conservar', type=int, default=3, help='Número de ZIPs a conservar (por defecto: 3)')
    parser.add_argument('--aplicar', action='store_true', help='Borra realmente los ZIPs excedentes')
    parser.add_argument('--json', action='store_true', dest='como_json', help='Imprime el resultado en JSON')
    args = parser.parse_args(argv)
    try:
        res = podar_releases(args.directorio, conservar=args.conservar, aplicar=args.aplicar)
    except ValueError as exc:
        res = {'ok': False, 'error': str(exc)}
    if args.como_json:
        print(json.dumps(res, ensure_ascii=False))
    else:
        modo = 'APLICADO' if res.get('aplicado') else 'SIMULACION'
        print(f"{modo}: conservados={len(res.get('conservados', []))} eliminados={len(res.get('eliminados', []))}")
    return 0 if res.get('ok') else 1

if __name__ == '__main__':
    sys.exit(main())
