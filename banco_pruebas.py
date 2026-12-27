from __future__ import annotations
import json
import importlib, io, sys, time
from contextlib import redirect_stdout
from pathlib import Path
from typing import Any
import tempfile

CARPETA_DEFECTO = Path("/content/TAAD-IA-0-4")
RUTA_REPORTE_DEFECTO = CARPETA_DEFECTO / "reportes_banco.jsonl"
PIEZAS = ["senal_guard", "log_guard", "config_guard"]

def correr_banco(
    carpeta: Path = CARPETA_DEFECTO,
    piezas: list[str] = PIEZAS,
    mostrar_detalle: bool = False,
    ruta_reporte: Path = RUTA_REPORTE_DEFECTO,
    umbral_ms: float | None = None) -> int:
    base = carpeta if carpeta.is_dir() else Path.cwd()
    if str(base) not in sys.path:
        sys.path.insert(0, str(base))

    ok_count = 0
    resultados_detalle: list[dict[str, Any]] = []
    print("=== RESUMEN BANCO ===")

    for nombre in piezas:
        t0 = time.perf_counter()
        buf = io.StringIO()
        try:
            mod = importlib.reload(sys.modules[nombre]) if nombre in sys.modules else importlib.import_module(nombre)
            fn = getattr(mod, "autoprueba", None)
            if not callable(fn):
                raise AttributeError("sin función autoprueba()")
            with redirect_stdout(buf):
                fn()
            ms = round((time.perf_counter() - t0) * 1000, 2)
            ok_count += 1
            resultados_detalle.append({"pieza": nombre, "ok": True, "ms": ms, "info": "OK"})
            print(f"[PASA ] {nombre:<15} {ms:6.1f} ms  OK")
        except Exception as exc:
            ms = round((time.perf_counter() - t0) * 1000, 2)
            info = f"{type(exc).__name__}: {exc}"
            resultados_detalle.append({"pieza": nombre, "ok": False, "ms": ms, "info": info})
            print(f"[FALLA] {nombre:<15} {ms:6.1f} ms  {info}")

    total = len(piezas)
    print(f"Total: {ok_count}/{total} piezas correctas")

    mod_rep = importlib.reload(sys.modules["reporte_guard"]) if "reporte_guard" in sys.modules else importlib.import_module("reporte_guard")
    guard = mod_rep.ReporteGuard(ruta_reporte)
    previo = guard.validar_jsonl()
    print(f"Historial previo: {previo['validos']}/{previo['total']} válidos, {previo['corruptos']} corruptos")
    _ruta_r = Path(ruta_reporte) if "ruta_reporte" in locals() and ruta_reporte else (base / "reportes_banco.jsonl")
    _prev_ls = [x for x in _ruta_r.read_text(encoding="utf-8").splitlines() if x.strip()] if _ruta_r.exists() else []
    _prev_ms = json.loads(_prev_ls[-1]).get("latencia_media_ms") if _prev_ls else None
    _media_actual = round(sum(float(r.get("ms", 0.0)) for r in resultados_detalle) / max(len(resultados_detalle), 1), 3)
    _delta_ms = round(_media_actual - float(_prev_ms), 3) if _prev_ms is not None else None
    _peor_pieza = max(resultados_detalle, key=lambda r: float(r.get("ms", 0.0)), default={}).get("pieza")
    _deltas_prev = [json.loads(x).get("meta", {}).get("delta_media_ms") for x in _prev_ls[-1:]] if "_prev_ls" in locals() else []
    _racha_subida = bool(_delta_ms is not None and float(_delta_ms) > 0 and len(_deltas_prev) == 1 and _deltas_prev[0] is not None and float(_deltas_prev[0]) > 0)
    _racha_prev = 0
    for _x in reversed(_prev_ls if "_prev_ls" in locals() else []):
        _d = json.loads(_x).get("meta", {}).get("delta_media_ms")
        if _d is not None and float(_d) > 0:
            _racha_prev += 1
        else:
            break
    _racha_subida_n = (_racha_prev + 1) if (_delta_ms is not None and float(_delta_ms) > 0) else 0
    _media_meta = round(sum(float(r.get("ms", 0.0)) for r in resultados_detalle) / max(len(resultados_detalle), 1), 3)
    _alerta_umbral = bool(umbral_ms is not None and _media_meta >= float(umbral_ms))
    _prev_medias = [json.loads(x).get("latencia_media_ms") for x in (_prev_ls[-4:] if "_prev_ls" in locals() else [])]
    _prev_medias = [float(m) for m in _prev_medias if m is not None]
    _media_5_ms = round(sum(_prev_medias + [_media_meta]) / max(len(_prev_medias) + 1, 1), 3)
    _prev_medias_10 = [json.loads(x).get("latencia_media_ms") for x in (_prev_ls[-9:] if "_prev_ls" in locals() else [])]
    _prev_medias_10 = [float(m) for m in _prev_medias_10 if m is not None]
    _media_10_ms = round(sum(_prev_medias_10 + [_media_meta]) / max(len(_prev_medias_10) + 1, 1), 3)
    reg = guard.guardar_resumen("banco_pruebas", ok_count, total, resultados_detalle, {"carpeta": str(base), "piezas": list(piezas), "umbral_ms": umbral_ms, "peor_pieza": _peor_pieza, "delta_media_ms": _delta_ms, "racha_subida": _racha_subida, "racha_subida_n": _racha_subida_n, "alerta_umbral": _alerta_umbral, "media_5_ms": _media_5_ms, "media_10_ms": _media_10_ms})
    if umbral_ms is not None:
        lentas = [r["pieza"] for r in resultados_detalle if float(r.get("ms", 0.0)) > umbral_ms]
        if lentas:
            print(f"AVISO latencia > {umbral_ms} ms: {lentas}")
    print(f"Reporte guardado: {ruta_reporte} ({reg['estado']})")
    print(f"Latencia media: {reg.get('latencia_media_ms', 0.0)} ms")
    peor = max(resultados_detalle, key=lambda r: float(r.get("ms", 0.0)), default={})
    print(f"Peor pieza: {peor.get('pieza')} ({peor.get('ms')} ms)")
    try:
        _p = Path(ruta_reporte) if "ruta_reporte" in locals() and ruta_reporte else (base / "reportes_banco.jsonl")
        _ls = [x for x in _p.read_text(encoding="utf-8").splitlines() if x.strip()] if _p.exists() else []
        if len(_ls) >= 2:
            import json as _json
            _prev = _json.loads(_ls[-2]).get("latencia_media_ms")
            if _prev is not None:
                print(f"Delta media: {float(reg.get('latencia_media_ms', 0.0)) - float(_prev):+.3f} ms")
                if "_media_5_ms" in locals(): print(f"Media 5 corridas: {_media_5_ms:.3f} ms")
                if "_media_10_ms" in locals(): print(f"Media 10 corridas: {_media_10_ms:.3f} ms")
                try:
                    _ruta_hist = Path(ruta_reporte) if "ruta_reporte" in locals() and ruta_reporte else (base / "reportes_banco.jsonl")
                    if _ruta_hist.exists():
                        _corruptas = 0
                        _total_lineas = 0
                        for _linea in _ruta_hist.read_text(encoding="utf-8").splitlines():
                            if not _linea.strip():
                                continue
                            _total_lineas += 1
                            try:
                                _obj = json.loads(_linea)
                                _media = _obj.get("latencia_media_ms")
                                _res = _obj.get("resultados")
                                _media_ok = (_media is None and isinstance(_res, list)) or (_media is not None and float(_media) >= 0)
                                if not isinstance(_obj, dict) or _obj.get("estado") not in ("PASA", "FALLA") or not _media_ok:
                                    _corruptas += 1
                            except Exception:
                                _corruptas += 1
                        print(f"Integridad historial: {_total_lineas - _corruptas}/{_total_lineas} válidos, {_corruptas} corruptos")
                        try:
                            _r_n = _racha_subida_n if "_racha_subida_n" in locals() else 0
                            _a_u = bool(_alerta_umbral) if "_alerta_umbral" in locals() else False
                            print(f"Estado telemetría: racha={_r_n}, alerta_umbral={_a_u}")
                            if "_media_5_ms" in locals() and umbral_ms is not None and float(_media_5_ms) >= float(umbral_ms):
                                print(f"AVISO: media_5_ms ({_media_5_ms:.3f} ms) >= umbral ({float(umbral_ms):.1f} ms)")
                        except Exception:
                            pass

                except Exception:
                    pass



                try:
                    _deltas = [json.loads(x).get("meta", {}).get("delta_media_ms") for x in _ls[-2:]] if "_ls" in locals() else []
                    if len(_deltas) == 2 and all(d is not None and float(d) > 0 for d in _deltas):
                        print(f"AVISO: Racha subida de latencia media ({_racha_subida_n} corridas)")
                except Exception:
                    pass

    except Exception:
        pass


    if ok_count != total:
        return 1
    if '_alerta_umbral' in locals() and bool(_alerta_umbral):
        return 2
    if '_corruptas' in locals() and int(_corruptas) > 0:
        return 3
    return 0
def autoprueba() -> None:
    from reporte_guard import ReporteGuard
    with tempfile.TemporaryDirectory() as tmp:
        ruta = Path(tmp) / "test_reportes.jsonl"
        guard = ReporteGuard(ruta)
        guard.guardar_resumen("test", 1, 1, [{"pieza": "x", "ok": True, "ms": 0.1, "info": "OK"}])
        ruta.open("a", encoding="utf-8").write("{corrupto\n")
        res = guard.validar_jsonl()
        assert res == {"total": 2, "validos": 1, "corruptos": 1}, res
