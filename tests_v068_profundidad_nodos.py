import json
import ci_guard as g


def _contar_nodos_pila(obj) -> int:
    total = 0
    pila = [obj]
    while pila:
        actual = pila.pop()
        total += 1
        if isinstance(actual, dict):
            pila.extend(actual.values())
        elif isinstance(actual, list):
            pila.extend(actual)
    return total


def test_limites_estructura_profundidad():
    arbol_prof_3 = {"id": "d-3", "arbol": {"n1": {"n2": "ok"}}}
    ok, info = g.validar_json_limites_estructura(
        arbol_prof_3, max_profundidad=3, max_nodos=50
    )
    assert ok, f"Esperaba OK en max_profundidad=3: {info}"

    arbol_prof_4 = {"id": "d-4", "arbol": {"n1": {"n2": {"n3": "ok"}}}}
    ok_err, info_err = g.validar_json_limites_estructura(
        arbol_prof_4, max_profundidad=3, max_nodos=50
    )
    assert not ok_err, f"Esperaba rechazo en max_profundidad=3: {info_err}"
    assert "Profundidad excedida" in str(info_err), info_err


def test_limites_estructura_nodos():
    doc = {"id": "n-1", "arbol": {"a": 1, "b": 2, "c": 3}}
    total = _contar_nodos_pila(doc)

    ok, info = g.validar_json_limites_estructura(
        doc, max_profundidad=8, max_nodos=total
    )
    assert ok, f"Esperaba OK en borde max_nodos={total}: {info}"

    ok_err, info_err = g.validar_json_limites_estructura(
        doc, max_profundidad=8, max_nodos=total - 1
    )
    assert not ok_err, f"Esperaba rechazo en max_nodos={total - 1}: {info_err}"
    assert "nodos excedido" in str(info_err).lower(), info_err


def test_esquema_combinado_contrato():
    req = {"id", "arbol"}
    allowed = {"id", "arbol"}

    payload_ok = json.dumps(
        {"id": "evt-068", "arbol": {"n1": "ok"}}, separators=(",", ":")
    )
    ok, _ = g.validar_json_esquema_combinado(
        payload_ok,
        claves_requeridas=req,
        claves_permitidas=allowed,
        max_bytes=4096,
        max_profundidad=8,
        max_nodos=50,
    )
    assert ok

    payload_extra = json.dumps(
        {"id": "evt-068", "arbol": {"n1": "ok"}, "extra": 1}, separators=(",", ":")
    )
    ok_extra, _ = g.validar_json_esquema_combinado(
        payload_extra,
        claves_requeridas=req,
        claves_permitidas=allowed,
        max_bytes=4096,
        max_profundidad=8,
        max_nodos=50,
    )
    assert not ok_extra

    ok_nodos, _ = g.validar_json_esquema_combinado(
        payload_ok,
        claves_requeridas=req,
        claves_permitidas=allowed,
        max_bytes=4096,
        max_profundidad=8,
        max_nodos=1,
    )
    assert not ok_nodos


def run_all():
    test_limites_estructura_profundidad()
    test_limites_estructura_nodos()
    test_esquema_combinado_contrato()
    print("TESTS_V068_PROFUNDIDAD_NODOS: OK")


if __name__ == "__main__":
    run_all()
