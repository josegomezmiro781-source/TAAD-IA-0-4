from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parent


def _paso(nombre: str, cmd: list[str]) -> dict[str, Any]:
    t0 = time.perf_counter()
    res = subprocess.run(cmd, text=True, capture_output=True, check=False)
    ms = round((time.perf_counter() - t0) * 1000.0, 2)
    return {
        "paso": nombre,
        "rc": res.returncode,
        "ok": res.returncode == 0,
        "ms": ms,
        "salida": (res.stdout or res.stderr).strip().splitlines()[-1] if (res.stdout or res.stderr).strip() else "",
    }


def correr_suite(repo: Path = REPO, salida_json: bool = False) -> int:
    pasos = [
        _paso("autoprueba_banco", [sys.executable, "-c", "import sys; sys.path.insert(0, '.'); import banco_pruebas; banco_pruebas.autoprueba(); print('AUTOPRUEBA OK')"]),
        _paso("cli_humo", [sys.executable, str(repo / "test_cli_humo.py")]),
        _paso("jsonl_ops", [sys.executable, str(repo / "test_jsonl_ops.py")]),
    ]
    todo_ok = all(p["ok"] for p in pasos)
    rc = 0 if todo_ok else 1

    if salida_json:
        print(json.dumps({"rc": rc, "ok": todo_ok, "pasos": pasos}, ensure_ascii=False))
    else:
        for p in pasos:
            estado = "PASA " if p["ok"] else "FALLA"
            print(f"[{estado}] {p['paso']:<18} {p['ms']:>7.2f} ms  {p['salida']}")
        print(f"Suite: {'OK' if todo_ok else 'FALLO'} ({sum(1 for p in pasos if p['ok'])}/{len(pasos)})")
    return rc


def _main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Ejecutor unico de validacion TAAD-IA-0-4")
    parser.add_argument("--json", action="store_true", dest="salida_json")
    args = parser.parse_args(argv)
    return correr_suite(repo=REPO, salida_json=bool(args.salida_json))


if __name__ == "__main__":
    raise SystemExit(_main())
