from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

RUTA_DEFECTO = Path("/content/TAAD-IA-0-4/reportes_banco.jsonl")


def rotar_jsonl(
    ruta: Path = RUTA_DEFECTO,
    conservar: int = 200,
    aplicar: bool = False,
) -> dict[str, Any]:
    if not ruta.exists():
        return {"existe": False, "ruta": str(ruta), "total": 0, "conservadas": 0, "aplicado": False}

    lineas_validas: list[str] = []
    total = 0
    corruptas = 0

    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if not linea.strip():
            continue
        total += 1
        try:
            obj = json.loads(linea)
        except Exception:
            corruptas += 1
            continue
        if isinstance(obj, dict) and obj.get("estado") in ("PASA", "FALLA"):
            lineas_validas.append(linea)
        else:
            corruptas += 1

    limite = max(1, int(conservar))
    recortadas = lineas_validas[-limite:]
    backup_path: Path | None = None

    if aplicar and total > len(recortadas):
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        backup_path = ruta.with_name(f"{ruta.stem}.bak.{stamp}{ruta.suffix}")
        backup_path.write_bytes(ruta.read_bytes())
        ruta.write_text(("\n".join(recortadas) + "\n") if recortadas else "", encoding="utf-8")

    return {
        "existe": True,
        "ruta": str(ruta),
        "total": total,
        "validas": len(lineas_validas),
        "corruptas": corruptas,
        "conservadas": len(recortadas),
        "aplicado": bool(aplicar and backup_path is not None),
        "backup": str(backup_path) if backup_path else None,
    }


def _main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Rotacion segura de reportes_banco.jsonl")
    parser.add_argument("--ruta", type=Path, default=RUTA_DEFECTO)
    parser.add_argument("--conservar", type=int, default=200)
    parser.add_argument("--aplicar", action="store_true")
    parser.add_argument("--json", action="store_true", dest="salida_json")
    args = parser.parse_args(argv)

    info = rotar_jsonl(args.ruta, args.conservar, args.aplicar)
    if args.salida_json:
        print(json.dumps(info, ensure_ascii=False))
    else:
        print(
            f"ROTACION {info['ruta']}: total={info['total']} validas={info.get('validas', 0)} "
            f"corruptas={info.get('corruptas', 0)} conservar={info['conservadas']} aplicado={info['aplicado']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
