import ci_guard as g

def run_all():
    ok, reqs = g.validar_json_claves_requeridas({"id": 1, "estado": "ok", "extra": 2}, {"id", "estado"})
    assert ok and reqs == ["estado", "id"]

    ok, msg = g.validar_json_claves_requeridas({"id": 1}, {"id", "estado"})
    assert not ok and "Faltan claves requeridas" in msg and "estado" in msg

    ok, msg = g.validar_json_claves_requeridas(["id"], {"id"})
    assert not ok and "objeto JSON" in msg

    print("TESTS_V059: OK")

if __name__ == "__main__":
    run_all()
