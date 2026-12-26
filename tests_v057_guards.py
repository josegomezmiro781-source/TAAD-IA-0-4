import ci_guard as g

def run_all():
    ok, size = g.validar_json_tamano_bytes('{"ok": true}', max_bytes=64)
    assert ok and size > 0

    ok, msg = g.validar_json_tamano_bytes("", max_bytes=64)
    assert not ok and "vacio" in msg

    ok, msg = g.validar_json_tamano_bytes(b"x" * 100, max_bytes=32)
    assert not ok and "Tamano excedido" in msg

    print("TESTS_V057: OK")

if __name__ == "__main__":
    run_all()
