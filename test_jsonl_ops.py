from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent
RESUMEN = REPO / "resumen_jsonl.py"
ROTAR = REPO / "rotar_jsonl.py"


def _run(script: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(script), *args],
        text=True,
        capture_output=True,
        check=False,
    )


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        ruta = Path(tmp) / "reportes_banco.jsonl"
        ruta.write_text(
            '{"estado":"PASA","latencia_media_ms":0.4,"resultados":[],"meta":{"racha_subida_n":0}}\n'
            '{CORRUPTO\n'
            '{"estado":"PASA","latencia_media_ms":0.6,"resultados":[],"meta":{"racha_subida_n":1}}\n',
            encoding="utf-8",
        )

        aud = _run(RESUMEN, "--ruta", str(ruta), "--ultimas", "5", "--json")
        assert aud.returncode == 3, f"rc={aud.returncode} stderr={aud.stderr}"
        info = json.loads(aud.stdout.strip().splitlines()[-1])
        assert info["total"] == 3 and info["validos"] == 2 and info["corruptos"] == 1

        rot = _run(ROTAR, "--ruta", str(ruta), "--conservar", "1", "--aplicar", "--json")
        assert rot.returncode == 0, f"rc={rot.returncode} stderr={rot.stderr}"
        rinfo = json.loads(rot.stdout.strip().splitlines()[-1])
        assert rinfo["aplicado"] is True and rinfo["conservadas"] == 1
        assert rinfo["backup"] and Path(rinfo["backup"]).exists()

        aud2 = _run(RESUMEN, "--ruta", str(ruta), "--ultimas", "5", "--json")
        assert aud2.returncode == 0, f"rc={aud2.returncode} stderr={aud2.stderr}"
        info2 = json.loads(aud2.stdout.strip().splitlines()[-1])
        assert info2["total"] == 1 and info2["validos"] == 1 and info2["corruptos"] == 0

    print("JSONL OPS OK")


if __name__ == "__main__":
    main()
