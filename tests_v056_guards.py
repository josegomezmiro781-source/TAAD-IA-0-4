import ci_guard as g

def run_all():
    ok, info = g.validar_json_limites_estructura({"a": [1, 2, {"b": 3}]}, max_profundidad=4, max_nodos=20)
    assert ok and info["nodos"] > 0

    profundo = {"x": 1}
    for _ in range(6):
        profundo = {"x": profundo}
    ok, msg = g.validar_json_limites_estructura(profundo, max_profundidad=4, max_nodos=50)
    assert not ok and "Profundidad excedida" in msg

    ancho = {f"k{i}": i for i in range(15)}
    ok, msg = g.validar_json_limites_estructura(ancho, max_profundidad=4, max_nodos=10)
    assert not ok and "Numero de nodos excedido" in msg

    print("TESTS_V056: OK")

if __name__ == "__main__":
    run_all()
