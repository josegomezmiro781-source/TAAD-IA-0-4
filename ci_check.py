"""
ci_check.py
Verificación local de suite completa para TAAD-IA-0-4 (Python 3 puro).
"""

import os
from pathlib import Path
import subprocess
import sys


def ejecutar_suite(base_dir: Path | None = None) -> int:
    raiz = Path(base_dir) if base_dir is not None else Path(__file__).resolve().parent
    env = dict(os.environ)
    env['PYTHONPATH'] = str(raiz)
    comandos = [
        [sys.executable, '-m', 'unittest', 'discover', '-s', str(raiz), '-p', 'test_*_guard.py'],
        [sys.executable, '-m', 'unittest', 'test_run_demos.py', 'test_stress_pipeline.py', 'test_verify_bundle.py'],
    ]
    for cmd in comandos:
        proc = subprocess.run(cmd, cwd=raiz, env=env, capture_output=True, text=True)
        if proc.returncode != 0:
            print(f'FALLO ({proc.returncode}):', ' '.join(cmd))
            if proc.stdout.strip():
                print(proc.stdout.strip())
            if proc.stderr.strip():
                print(proc.stderr.strip())
            return proc.returncode
    return 0


if __name__ == '__main__':
    raise SystemExit(ejecutar_suite())
