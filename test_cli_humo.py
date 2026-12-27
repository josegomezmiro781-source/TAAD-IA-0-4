from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent
BANCO = REPO / "banco_pruebas.py"
PIEZAS_BASE = ("senal_guard.py", "log_guard.py", "config_guard.py", "reporte_guard.py")


def _copiar_piezas(destino: Path) -> None:
    for nombre in PIEZAS_BASE:
        origen = REPO / nombre
        if origen.exists():
            shutil.copy2(origen, destino / nombre)


def _ejecutar_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(BANCO), *args],
        text=True,
        capture_output=True,
        check=False,
    )


def main() -> None:
    assert BANCO.exists(), f"No existe {BANCO}"

    # 1. Código 0 + --json + tolerancia de delta
    with tempfile.TemporaryDirectory() as tmp:
        tdir = Path(tmp)
        _copiar_piezas(tdir)
        res = _ejecutar_cli("--carpeta", str(tdir), "--umbral-ms", "50.0", "--tolerancia-delta-ms", "0.05", "--json")
        assert res.returncode == 0, f"rc0={res.returncode} stderr={res.stderr}"
        payload = json.loads(res.stdout.strip().splitlines()[-1])
        assert payload["rc"] == 0
        assert payload["estado"] == "PASA"
        assert payload["total"] == 3
        assert payload["tolerancia_delta_ms"] == 0.05

    # 2. Código 1 (pieza inexistente)
    with tempfile.TemporaryDirectory() as tmp:
        tdir = Path(tmp)
        res = _ejecutar_cli("--carpeta", str(tdir), "--piezas", "pieza_inexistente", "--json")
        assert res.returncode == 1, f"rc1={res.returncode} stderr={res.stderr}"
        payload = json.loads(res.stdout.strip().splitlines()[-1])
        assert payload["rc"] == 1
        assert payload["estado"] == "FALLA"

    # 3. Código 2 (alerta de umbral)
    with tempfile.TemporaryDirectory() as tmp:
        tdir = Path(tmp)
        _copiar_piezas(tdir)
        res = _ejecutar_cli("--carpeta", str(tdir), "--umbral-ms", "0.001", "--json")
        assert res.returncode == 2, f"rc2={res.returncode} stderr={res.stderr}"
        payload = json.loads(res.stdout.strip().splitlines()[-1])
        assert payload["rc"] == 2
        assert payload["alerta_umbral"] is True

    # 4. Código 3 (historial corrupto)
    with tempfile.TemporaryDirectory() as tmp:
        tdir = Path(tmp)
        _copiar_piezas(tdir)
        jsonl = tdir / "reportes_banco.jsonl"
        jsonl.write_text("{CORRUPTO\n", encoding="utf-8")
        res = _ejecutar_cli("--carpeta", str(tdir), "--ruta-reporte", str(jsonl), "--umbral-ms", "50.0", "--json")
        assert res.returncode == 3, f"rc3={res.returncode} stderr={res.stderr}"
        payload = json.loads(res.stdout.strip().splitlines()[-1])
        assert payload["rc"] == 3
        assert payload["integridad_historial"]["corruptos"] >= 1

    print("CLI HUMO OK: 0, 1, 2, 3 + --json + tol")


if __name__ == "__main__":
    main()
