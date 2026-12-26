import ci_guard as g

def run_all():
    ok, keys = g.validar_json_claves_permitidas({"a": 1, "b": 2}, {"a", "b", "c"})
    assert ok and keys == ["a", "b"]

    ok, msg = g.validar_json_claves_permitidas({"a": 1, "extra": 9}, {"a"})
    assert not ok and "Claves no permitidas" in msg

    ok, msg = g.validar_json_claves_permitidas([], {"a"})
    assert not ok and "objeto JSON" in msg

    print("TESTS_V058: OK")

if __name__ == "__main__":
    run_all()
