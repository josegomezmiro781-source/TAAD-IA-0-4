import ci_guard as g

def run_all():
    ok, res = g.validar_json_esquema_combinado(
        '{"id": 1, "estado": "ok"}',
        claves_requeridas={"id", "estado"},
        claves_permitidas={"id", "estado", "extra"},
        max_bytes=256,
        max_profundidad=4,
        max_nodos=20,
    )
    assert ok and res["validado"] == "v0.6.0"

    ok, msg = g.validar_json_esquema_combinado(
        '{"id": 1}',
        claves_requeridas={"id", "estado"},
        claves_permitidas={"id", "estado"},
    )
    assert not ok and "Faltan claves requeridas" in msg

    ok, msg = g.validar_json_esquema_combinado(
        '{"id": 1, "estado": "ok", "colado": 9}',
        claves_requeridas={"id", "estado"},
        claves_permitidas={"id", "estado"},
    )
    assert not ok and "Claves no permitidas" in msg

    ok, msg = g.validar_json_esquema_combinado("{rota", max_bytes=256)
    assert not ok and "JSON invalido" in msg

    print("TESTS_V060: OK")

if __name__ == "__main__":
    run_all()
