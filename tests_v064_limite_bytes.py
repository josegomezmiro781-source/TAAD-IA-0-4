import json
import ci_guard as g


def run_all():
    req = {"id", "estado"}
    allowed = {"id", "estado", "nota"}

    base_obj = {"id": "evt-064", "estado": "ok", "nota": "abc"}
    payload_str = json.dumps(base_obj, separators=(",", ":"))
    exact_bytes = len(payload_str.encode("utf-8"))

    # 1. Exactamente en el limite max_bytes (str)
    ok, res = g.validar_json_esquema_combinado(
        payload_str,
        claves_requeridas=req,
        claves_permitidas=allowed,
        max_bytes=exact_bytes,
    )
    assert ok and isinstance(res, dict), f"Debia pasar en max_bytes={exact_bytes}: {res}"

    # 2. Un byte por encima del limite
    ok, msg = g.validar_json_esquema_combinado(
        payload_str,
        claves_requeridas=req,
        claves_permitidas=allowed,
        max_bytes=exact_bytes - 1,
    )
    assert not ok and msg, "Debia rechazar al superar max_bytes por 1 byte"

    # 3. Payload bytes exacto en UTF-8 con caracteres multibyte
    utf8_obj = {"id": "evt-ñ", "estado": "ok", "nota": "áéíóú"}
    utf8_bytes = json.dumps(utf8_obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    ok, res = g.validar_json_esquema_combinado(
        utf8_bytes,
        claves_requeridas=req,
        claves_permitidas=allowed,
        max_bytes=len(utf8_bytes),
    )
    assert ok, f"Debia pasar bytes UTF-8 exactos: {res}"

    ok, msg = g.validar_json_esquema_combinado(
        utf8_bytes,
        claves_requeridas=req,
        claves_permitidas=allowed,
        max_bytes=len(utf8_bytes) - 1,
    )
    assert not ok and msg, "Debia rechazar bytes UTF-8 1 byte sobre el limite"

    print("TESTS_V064_LIMITE_BYTES: OK")


if __name__ == "__main__":
    run_all()
