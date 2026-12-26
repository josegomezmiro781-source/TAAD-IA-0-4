import json
import ci_guard as g


def run_all():
    req = {"id", "timestamp", "estado", "metricas"}
    allowed = {"id", "timestamp", "estado", "metricas", "origen"}

    # 1. Payload real como str UTF-8 con anidamiento moderado
    payload_ok = json.dumps({
        "id": "evt-2026-12-26-01",
        "timestamp": "2026-12-26T14:52:00Z",
        "estado": "estable",
        "origen": "colab-sim",
        "metricas": {"latencia_ms": 12.4, "saturacion": 0.0, "muestras": [1, 2, 3]},
    })
    ok, res = g.validar_json_esquema_combinado(
        payload_ok,
        claves_requeridas=req,
        claves_permitidas=allowed,
        max_bytes=4096,
        max_profundidad=5,
        max_nodos=100,
    )
    assert ok and res["validado"] == "v0.6.0", f"Fallo payload str: {res}"

    # 2. Payload real como bytes UTF-8
    payload_bytes = payload_ok.encode("utf-8")
    ok, res = g.validar_json_esquema_combinado(
        payload_bytes,
        claves_requeridas=req,
        claves_permitidas=allowed,
        max_bytes=4096,
    )
    assert ok, f"Fallo payload bytes: {res}"

    # 3. Payload ya parseado (dict)
    payload_dict = json.loads(payload_ok)
    ok, res = g.validar_json_esquema_combinado(
        payload_dict,
        claves_requeridas=req,
        claves_permitidas=allowed,
    )
    assert ok, f"Fallo payload dict: {res}"

    # 4. Rechazo por exceso de bytes
    ok, msg = g.validar_json_esquema_combinado(
        payload_ok,
        claves_requeridas=req,
        claves_permitidas=allowed,
        max_bytes=64,
    )
    assert not ok and msg, "Debia rechazar por tamano en bytes"

    # 5. Rechazo por profundidad excesiva
    profundo = json.dumps({
        "id": "evt-deep",
        "timestamp": "2026-12-26T14:52:00Z",
        "estado": "ok",
        "metricas": {"a": {"b": {"c": {"d": {"e": 1}}}}},
    })
    ok, msg = g.validar_json_esquema_combinado(
        profundo,
        claves_requeridas=req,
        claves_permitidas=allowed,
        max_profundidad=3,
    )
    assert not ok and msg, "Debia rechazar por profundidad"

    # 6. Rechazo por clave requerida ausente
    sin_estado = json.dumps({
        "id": "evt-sin-estado",
        "timestamp": "2026-12-26T14:52:00Z",
        "metricas": {"ok": True},
    })
    ok, msg = g.validar_json_esquema_combinado(
        sin_estado,
        claves_requeridas=req,
        claves_permitidas=allowed,
    )
    assert not ok and "Faltan claves requeridas" in msg, f"Respuesta inesperada: {msg}"

    # 7. Rechazo por clave no permitida
    con_extra = json.dumps({
        "id": "evt-extra",
        "timestamp": "2026-12-26T14:52:00Z",
        "estado": "ok",
        "metricas": {"ok": True},
        "debug_token": "leak",
    })
    ok, msg = g.validar_json_esquema_combinado(
        con_extra,
        claves_requeridas=req,
        claves_permitidas=allowed,
    )
    assert not ok and "Claves no permitidas" in msg, f"Respuesta inesperada: {msg}"

    print("TESTS_V062_ESQUEMA_REAL: OK")


if __name__ == "__main__":
    run_all()
