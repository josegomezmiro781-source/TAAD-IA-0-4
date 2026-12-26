import json
import time
import ci_guard as g


def run_all():
    req = {"id", "timestamp", "estado", "metricas"}
    allowed = {"id", "timestamp", "estado", "metricas", "origen"}

    base_payload = {
        "id": "evt-066",
        "timestamp": "2026-12-26T15:07:00Z",
        "estado": "estable",
        "origen": "colab-bench",
        "metricas": {
            "latencia_ms": 4.2,
            "items": list(range(50)),
        },
    }
    raw_str = json.dumps(base_payload, separators=(",", ":"))
    raw_bytes = raw_str.encode("utf-8")

    # Calentamiento
    for _ in range(20):
        ok, _ = g.validar_json_esquema_combinado(
            raw_str,
            claves_requeridas=req,
            claves_permitidas=allowed,
            max_bytes=16384,
            max_profundidad=6,
            max_nodos=500,
        )
        assert ok

    # Medicion de latencia en lotes
    iteraciones = 500
    t0 = time.perf_counter()
    for _ in range(iteraciones):
        ok, _ = g.validar_json_esquema_combinado(
            raw_str,
            claves_requeridas=req,
            claves_permitidas=allowed,
            max_bytes=16384,
            max_profundidad=6,
            max_nodos=500,
        )
        assert ok
    dt_str_ms = (time.perf_counter() - t0) * 1000.0

    t0 = time.perf_counter()
    for _ in range(iteraciones):
        ok, _ = g.validar_json_esquema_combinado(
            raw_bytes,
            claves_requeridas=req,
            claves_permitidas=allowed,
            max_bytes=16384,
            max_profundidad=6,
            max_nodos=500,
        )
        assert ok
    dt_bytes_ms = (time.perf_counter() - t0) * 1000.0

    # Umbral conservador para entornos compartidos (Colab)
    assert dt_str_ms < 2500.0, f"Latencia str alta: {dt_str_ms:.1f} ms"
    assert dt_bytes_ms < 2500.0, f"Latencia bytes alta: {dt_bytes_ms:.1f} ms"

    print(
        f"TESTS_V066_LATENCIA_JSON: OK "
        f"(str={dt_str_ms:.1f}ms/{iteraciones}, bytes={dt_bytes_ms:.1f}ms/{iteraciones})"
    )


if __name__ == "__main__":
    run_all()
