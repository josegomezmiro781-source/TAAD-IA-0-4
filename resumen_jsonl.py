from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

RUTA_DEFECTO = Path("/content/TAAD-IA-0-4/reportes_banco.jsonl")


def auditar_jsonl(ruta: Path = RUTA_DEFECTO, ultimas: int = 10) -> dict[str, Any]:
    if not ruta.exists():
        return {"existe": False, "ruta": str(ruta), "total": 0, "validos": 0, "corruptos": 0}

    validos: list[dict[str, Any]] = []
    total = 0
    corruptos = 0

    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if not linea.strip():
            continue
        total += 1
        try:
            obj = json.loads(linea)
        except Exception:
            corruptos += 1
            continue
        if not isinstance(obj, dict) or obj.get("estado") not in ("PASA", "FALLA"):
            corruptos += 1
            continue
        media = obj.get("latencia_media_ms")
        res = obj.get("resultados")
        if media is not None and not (isinstance(media, (int, float)) and float(media) >= 0):
            corruptos += 1
            continue
        if media is None and not isinstance(res, list):
            corruptos += 1
            continue
        validos.append(obj)

    ventana = validos[-max(1, int(ultimas)):] if validos else []
    medias = [float(o["latencia_media_ms"]) for o in ventana if isinstance(o.get("latencia_media_ms"), (int, float))]
    ultimo = validos[-1] if validos else {}
    meta_ultimo = ultimo.get("meta") if isinstance(ultimo.get("meta"), dict) else {}

    delta_ultima_ms: float | None = None
    if len(validos) >= 2:
        m_prev = validos[-2].get("latencia_media_ms")
        m_curr = ultimo.get("latencia_media_ms")
        if (
            isinstance(m_prev, (int, float)) and not isinstance(m_prev, bool)
            and isinstance(m_curr, (int, float)) and not isinstance(m_curr, bool)
        ):
            delta_ultima_ms = round(float(m_curr) - float(m_prev), 3)

    return {
        "existe": True,
        "ruta": str(ruta),
        "total": total,
        "validos": len(validos),
        "corruptos": corruptos,
        "ultimo_estado": ultimo.get("estado"),
        "ultima_media_ms": ultimo.get("latencia_media_ms"),
        "media_ventana_ms": round(sum(medias) / len(medias), 3) if medias else None,
        "delta_ultima_ms": delta_ultima_ms,
        "racha_subida_n": meta_ultimo.get("racha_subida_n", 0),
        "alerta_umbral": bool(meta_ultimo.get("alerta_umbral", False)),
    }


def _main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Auditoria rapida de reportes_banco.jsonl")
    parser.add_argument("--ruta", type=Path, default=RUTA_DEFECTO)
    parser.add_argument("--ultimas", type=int, default=10)
    parser.add_argument("--json", action="store_true", dest="salida_json")
    args = parser.parse_args(argv)

    info = auditar_jsonl(args.ruta, args.ultimas)
    if args.salida_json:
        print(json.dumps(info, ensure_ascii=False))
    else:
        delta = info.get("delta_ultima_ms")
        delta_txt = f"{delta:+.3f} ms" if isinstance(delta, (int, float)) else "n/a"
        print(
            f"JSONL {info['ruta']}: {info['validos']}/{info['total']} validos, "
            f"{info['corruptos']} corruptos, ultimo={info['ultimo_estado']} "
            f"({info.get('ultima_media_ms')} ms, v{args.ultimas}={info.get('media_ventana_ms')} ms, "
            f"racha={info.get('racha_subida_n')}, delta={delta_txt})"
        )
    return 3 if info["corruptos"] > 0 else 0


if __name__ == "__main__":
    raise SystemExit(_main())
