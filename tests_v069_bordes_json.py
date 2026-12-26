import json
import ci_guard as g


def test_limites_bordes():
    # Estructura vacía / escalar raíz
    ok_empty, _ = g.validar_json_limites_estructura({}, max_profundidad=2, max_nodos=5)
    assert ok_empty

    ok_scalar, _ = g.validar_json_limites_estructura("ok", max_profundidad=1, max_nodos=1)
    assert ok_scalar

    # Lista anidada y rechazo por nodos=1
    ok_list, _ = g.validar_json_limites_estructura([1, 2], max_profundidad=2, max_nodos=5)
    assert ok_list

    ok_nodos, _ = g.validar_json_limites_estructura([1, 2], max_profundidad=5, max_nodos=1)
    assert not ok_nodos


def test_combinado_bordes():
    req = {"id"}
    allowed = {"id", "meta"}

    # JSON inválido
    ok_bad_json, _ = g.validar_json_esquema_combinado(
        "{no-json", claves_requeridas=req, claves_permitidas=allowed,
        max_bytes=4096, max_profundidad=5, max_nodos=20,
    )
    assert not ok_bad_json

    # Clave requerida ausente
    ok_missing, _ = g.validar_json_esquema_combinado(
        json.dumps({"meta": 1}), claves_requeridas=req, claves_permitidas=allowed,
        max_bytes=4096, max_profundidad=5, max_nodos=20,
    )
    assert not ok_missing

    # Límite exacto de max_bytes
    payload = json.dumps({"id": "evt-069"}, separators=(",", ":"))
    max_b = len(payload.encode("utf-8"))
    ok_exact, _ = g.validar_json_esquema_combinado(
        payload, claves_requeridas=req, claves_permitidas=allowed,
        max_bytes=max_b, max_profundidad=5, max_nodos=20,
    )
    assert ok_exact

    ok_over, _ = g.validar_json_esquema_combinado(
        payload, claves_requeridas=req, claves_permitidas=allowed,
        max_bytes=max_b - 1, max_profundidad=5, max_nodos=20,
    )
    assert not ok_over


def run_all():
    test_limites_bordes()
    test_combinado_bordes()
    print("TESTS_V069_BORDES_JSON: OK")


if __name__ == "__main__":
    run_all()
