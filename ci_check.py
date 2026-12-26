"""ci_check.py - Verificación completa delegando en ci_guard.ejecutar_ci."""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

from ci_guard import ejecutar_ci


def ejecutar_suite(base_dir: Path | None = None) -> int:
    raiz = Path(base_dir).resolve() if base_dir is not None else Path(__file__).resolve().parent
    res = ejecutar_ci(raiz, patron="test_*_guard.py")
    rc = int(res.get("rc", 1))
    if rc != 0:
        print(f"FALLO ({rc}): ci_guard en {raiz}")
        return rc

    env = dict(os.environ, PYTHONPATH=str(raiz), PYTHONDONTWRITEBYTECODE="1")
    extra_cmd = [
        sys.executable,
        "-B",
        "-m",
        "unittest",
        "test_run_demos.py",
        "test_stress_pipeline.py",
        "test_verify_bundle.py",
    ]
    proc = subprocess.run(extra_cmd, cwd=raiz, env=env, capture_output=True, text=True)
    if proc.returncode != 0:
        print(f"FALLO ({proc.returncode}):", " ".join(extra_cmd))
        if proc.stdout.strip():
            print(proc.stdout.strip())
        if proc.stderr.strip():
            print(proc.stderr.strip())
        return proc.returncode

    pruebas = res.get("pruebas", 0)
    residuos = len(res.get("residuos") or [])
    print(f"OK: guards={pruebas} residuos={residuos} extra=OK")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verifica la suite completa de TAAD-IA-0-4.")
    parser.add_argument("directorio", nargs="?", default=".", help="Directorio raíz del repositorio")
    args = parser.parse_args(argv)
    return ejecutar_suite(Path(args.directorio))


if __name__ == "__main__":
    raise SystemExit(main())
