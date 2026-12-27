from __future__ import annotations

import argparse
import importlib
import json
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

from reporte_guard import ReporteGuard

CARPETA_DEFECTO = Path("/content/TAAD-IA-0-4")
RUTA_REPORTE_DEFECTO = CARPETA_DEFECTO / "reportes_banco.jsonl"
PIEZAS_DEFECTO = ["senal_guard", "log_guard", "config_guard"]
TOLERANCIA_DELTA_MS_DEFECTO = 0.05


def _cargar_linea_jsonl(linea: str) -> dict[str, Any] | None:
    try:
        obj = json.loads(linea)
    except Exception:
        return None
    return obj if isinstance(obj, dict) else None


def _leer_historial(ruta: Path) -> tuple[list[dict[str, Any]], int, int]:
    if not ruta.exists():
        return [], 0, 0
    validos: list[dict[str, Any]] = []
    total = 0
    corruptos = 0
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if not linea.strip():
            continue
        total += 1
        obj = _cargar_linea_jsonl(linea)
        if obj is None:
            corruptos += 1
            continue
        estado = obj.get("estado")
        media = obj.get("latencia_media_ms")
        resultados = obj.get("resultados")
        media_ok = (media is None and isinstance(resultados, list)) or (
            media is not None and isinstance(media, (int, float)) and float(media) >= 0
        )
        if estado not in ("PASA", "FALLA") or not media_ok:
            corruptos += 1
            continue
        validos.append(obj)
    return validos, total, corruptos


def _evaluar_pieza(base: Path, nombre: str) -> dict[str, Any]:
    t0: float | None = None
    try:
        mod = importlib.import_module(nombre)
        importlib.reload(mod)
        t0 = time.perf_counter()
        if hasattr(mod, "autoprueba"):
            mod.autoprueba()
        ms = round((time.perf_counter() - t0) * 1000.0, 3)
        return {"pieza": nombre, "ok": True, "ms": ms, "info": "OK"}
    except Exception as exc:
        ms = round((time.perf_counter() - t0) * 1000.0, 3) if t0 is not None else 0.0
        return {"pieza": nombre, "ok": False, "ms": ms, "info": f"ERROR: {exc}"}


def correr_banco(
    carpeta: Path = CARPETA_DEFECTO,
    piezas: list[str] = PIEZAS_DEFECTO,
    mostrar_detalle: bool = False,
    ruta_reporte: Path = RUTA_REPORTE_DEFECTO,
    umbral_ms: float | None = None,
    salida_json: bool = False,
    tolerancia_delta_ms: float = TOLERANCIA_DELTA_MS_DEFECTO,
) -> int:
    base = Path(carpeta)
    if str(base) not in sys.path:
        sys.path.insert(0, str(base))

    if base != CARPETA_DEFECTO and (not ruta_reporte or Path(ruta_reporte) == RUTA_REPORTE_DEFECTO):
        ruta_r = base / "reportes_banco.jsonl"
    else:
        ruta_r = Path(ruta_reporte) if ruta_reporte else (base / "reportes_banco.jsonl")

    prev_validos, prev_total, prev_corruptos = _leer_historial(ruta_r)
    prev_ms = prev_validos[-1].get("latencia_media_ms") if prev_validos else None

    resultados: list[dict[str, Any]] = []
    for pieza in piezas:
        resultados.append(_evaluar_pieza(base, pieza))

    ok_count = sum(1 for r in resultados if r["ok"])
    total = len(resultados)
    media_actual = round(sum(float(r["ms"]) for r in resultados) / max(total, 1), 3)
    delta_ms = round(media_actual - float(prev_ms), 3) if isinstance(prev_ms, (int, float)) else None
    peor = max(resultados, key=lambda r: float(r["ms"]), default={"pieza": "-", "ms": 0.0})

    tol = max(0.0, float(tolerancia_delta_ms))
    racha_prev = 0
    for obj in reversed(prev_validos):
        meta = obj.get("meta")
        d = meta.get("delta_media_ms") if isinstance(meta, dict) else None
        if isinstance(d, (int, float)) and float(d) > tol:
            racha_prev += 1
        else:
            break
    racha_subida_n = (racha_prev + 1) if (delta_ms is not None and delta_ms > tol) else 0
    racha_subida = racha_subida_n >= 2

    lentas = [r["pieza"] for r in resultados if umbral_ms is not None and float(r["ms"]) > float(umbral_ms)]
    prev_medias = [float(o["latencia_media_ms"]) for o in prev_validos[-4:] if isinstance(o.get("latencia_media_ms"), (int, float))]
    media_5_ms = round(sum(prev_medias + [media_actual]) / max(len(prev_medias) + 1, 1), 3)
    prev_medias_10 = [float(o["latencia_media_ms"]) for o in prev_validos[-9:] if isinstance(o.get("latencia_media_ms"), (int, float))]
    media_10_ms = round(sum(prev_medias_10 + [media_actual]) / max(len(prev_medias_10) + 1, 1), 3)

    alerta_umbral = bool(
        umbral_ms is not None and (bool(lentas) or media_actual >= float(umbral_ms) or media_5_ms >= float(umbral_ms))
    )

    guard = ReporteGuard(ruta_r)
    meta = {
        "carpeta": str(base),
        "piezas": list(piezas),
        "umbral_ms": umbral_ms,
        "tolerancia_delta_ms": tol,
        "peor_pieza": peor.get("pieza"),
        "delta_media_ms": delta_ms,
        "racha_subida": racha_subida,
        "racha_subida_n": racha_subida_n,
        "alerta_umbral": alerta_umbral,
        "media_5_ms": media_5_ms,
        "media_10_ms": media_10_ms,
    }
    reg = guard.guardar_resumen("banco_pruebas", ok_count, total, resultados, meta)
    post_validos, post_total, post_corruptos = _leer_historial(ruta_r)

    if ok_count != total:
        rc = 1
    elif alerta_umbral:
        rc = 2
    elif post_corruptos > 0:
        rc = 3
    else:
        rc = 0

    if salida_json:
        payload = {
            "rc": rc,
            "estado": reg["estado"],
            "ok": ok_count,
            "total": total,
            "ruta_reporte": str(ruta_r),
            "latencia_media_ms": media_actual,
            "delta_media_ms": delta_ms,
            "tolerancia_delta_ms": tol,
            "media_5_ms": media_5_ms,
            "media_10_ms": media_10_ms,
            "peor_pieza": peor.get("pieza"),
            "racha_subida_n": racha_subida_n,
            "alerta_umbral": alerta_umbral,
            "historial_previo": {"validos": len(prev_validos), "total": prev_total, "corruptos": prev_corruptos},
            "integridad_historial": {"validos": len(post_validos), "total": post_total, "corruptos": post_corruptos},
            "resultados": resultados,
        }
        print(json.dumps(payload, ensure_ascii=False))
        return rc

    print("=== RESUMEN BANCO ===")
    for r in resultados:
        etiqueta = "PASA " if r["ok"] else "FALLA"
        linea_info = r["info"] if mostrar_detalle or not r["ok"] else "OK"
        print(f"[{etiqueta}] {r['pieza']:<18} {r['ms']:>5.1f} ms  {linea_info}")
    print(f"Total: {ok_count}/{total} piezas correctas")
    print(f"Historial previo: {len(prev_validos)}/{prev_total} válidos, {prev_corruptos} corruptos")
    if lentas:
        print(f"AVISO latencia > {umbral_ms} ms: {lentas}")
    print(f"Reporte guardado: {ruta_r} ({reg['estado']})")
    print(f"Latencia media: {media_actual} ms")
    print(f"Peor pieza: {peor.get('pieza')} ({peor.get('ms')} ms)")
    if delta_ms is not None:
        print(f"Delta media: {delta_ms:+.3f} ms (tol={tol:.3f} ms)")
    print(f"Media 5 corridas: {media_5_ms:.3f} ms")
    print(f"Media 10 corridas: {media_10_ms:.3f} ms")
    print(f"Integridad historial: {len(post_validos)}/{post_total} válidos, {post_corruptos} corruptos")
    print(f"Estado telemetría: racha={racha_subida_n}, alerta_umbral={alerta_umbral}")
    if umbral_ms is not None and media_5_ms >= float(umbral_ms):
        print(f"AVISO: media_5_ms ({media_5_ms:.3f} ms) >= umbral ({float(umbral_ms):.1f} ms)")
    if racha_subida:
        print(f"AVISO: Racha subida de latencia media ({racha_subida_n} corridas)")
    return rc


def _parsear_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Banco de pruebas TAAD-IA-0-4")
    parser.add_argument("--carpeta", type=Path, default=CARPETA_DEFECTO)
    parser.add_argument("--piezas", nargs="+", default=list(PIEZAS_DEFECTO))
    parser.add_argument("--ruta-reporte", type=Path, default=RUTA_REPORTE_DEFECTO)
    parser.add_argument("--umbral-ms", type=float, default=None)
    parser.add_argument("--tolerancia-delta-ms", type=float, default=TOLERANCIA_DELTA_MS_DEFECTO)
    parser.add_argument("--detalle", action="store_true")
    parser.add_argument("--json", action="store_true", dest="salida_json")
    return parser.parse_args(argv)


def _main(argv: list[str] | None = None) -> int:
    args = _parsear_args(argv)
    return correr_banco(
        carpeta=args.carpeta,
        piezas=list(args.piezas),
        mostrar_detalle=bool(args.detalle),
        ruta_reporte=args.ruta_reporte,
        umbral_ms=args.umbral_ms,
        salida_json=bool(args.salida_json),
        tolerancia_delta_ms=float(args.tolerancia_delta_ms),
    )


if __name__ == "__main__":
    raise SystemExit(_main())


def autoprueba() -> None:
    from reporte_guard import ReporteGuard
    with tempfile.TemporaryDirectory() as tmp:
        ruta = Path(tmp) / "test_reportes.jsonl"
        guard = ReporteGuard(ruta)
        guard.guardar_resumen("test", 1, 1, [{"pieza": "x", "ok": True, "ms": 0.1, "info": "OK"}])
        ruta.open("a", encoding="utf-8").write("{corrupto\n")
        res = guard.validar_jsonl()
        assert res == {"total": 2, "validos": 1, "corruptos": 1}, res

def _parsear_args(argv: list[str] | None = None) -> Any:
    import argparse

    parser = argparse.ArgumentParser(description="Banco de pruebas TAAD-IA-0-4")
    parser.add_argument("--carpeta", type=Path, default=CARPETA_DEFECTO)
    parser.add_argument("--piezas", nargs="+", default=list(PIEZAS_DEFECTO))
    parser.add_argument("--ruta-reporte", type=Path, default=RUTA_REPORTE_DEFECTO)
    parser.add_argument("--umbral-ms", type=float, default=None)
    parser.add_argument("--detalle", action="store_true")
    return parser.parse_args(argv)


def _main(argv: list[str] | None = None) -> int:
    args = _parsear_args(argv)
    return correr_banco(
        carpeta=args.carpeta,
        piezas=list(args.piezas),
        mostrar_detalle=bool(args.detalle),
        ruta_reporte=args.ruta_reporte,
        umbral_ms=args.umbral_ms,
    )


if __name__ == "__main__":
    raise SystemExit(_main())
