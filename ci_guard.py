"""ci_guard.py - Ejecutor de suite y comprobación de limpieza para CI."""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

def ejecutar_ci(directorio: str | Path, patron: str = 'test_*_guard.py') -> dict[str, object]:
    base = Path(directorio)
    if not base.is_dir():
        return {'ok': False, 'error': 'NO_EXISTE', 'directorio': str(base), 'pruebas': 0}
    env = dict(os.environ, PYTHONPATH=str(base), PYTHONDONTWRITEBYTECODE='1')
    proc = subprocess.run(
        [sys.executable, '-B', '-m', 'unittest', 'discover', '-s', str(base), '-t', str(base), '-p', patron],
        cwd=base,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )
    salida = (proc.stdout or '') + (proc.stderr or '')
    match = re.search(r'Ran (\d+) tests?', salida)
    pruebas = int(match.group(1)) if match else 0
    residuos = sorted(
        p.name for p in base.iterdir()
        if p.name.endswith(('.orig', '.rej', '.tmp', '.bak'))
    )
    ok = (proc.returncode == 0) and (pruebas > 0) and (not residuos)
    return {
        'ok': ok,
        'rc': proc.returncode,
        'pruebas': pruebas,
        'residuos': residuos,
        'directorio': str(base),
    }

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Ejecuta la suite de pruebas y verifica residuos en el repo.')
    parser.add_argument('directorio', nargs='?', default='.', help='Directorio del repositorio')
    parser.add_argument('--patron', default='test_*_guard.py', help='Patrón de tests (por defecto: test_*_guard.py)')
    parser.add_argument('--json', action='store_true', dest='como_json', help='Imprime el resultado en JSON')
    args = parser.parse_args(argv)
    res = ejecutar_ci(args.directorio, patron=args.patron)
    if args.como_json:
        print(json.dumps(res, ensure_ascii=False))
    else:
        estado = 'OK' if res['ok'] else 'FALLO'
        print(f"{estado}: pruebas={res['pruebas']} residuos={len(res.get('residuos', []))}")
    return 0 if res['ok'] else 1

if __name__ == '__main__':
    sys.exit(main())
