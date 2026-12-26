import ci_guard as g

def run_all():
    ok, data = g.validar_json_esquema_minimo({"version": "0.5.5", "guards": 39}, {"version": str, "guards": int})
    assert ok and data["guards"] == 39

    ok, msg = g.validar_json_esquema_minimo({"version": "0.5.5", "guards": True}, {"version": str, "guards": int})
    assert not ok and "bool no permitido" in msg

    ok, msg = g.validar_json_esquema_minimo({"version": 5}, {"version": str})
    assert not ok and "Tipo incompatible" in msg

    print("TESTS_V055: OK")

if __name__ == "__main__":
    run_all()
