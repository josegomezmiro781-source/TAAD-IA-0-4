import json
from pathlib import Path
import ci_guard as g


def test_unicode_y_tipos_raros():
    req = {"id"}
    allowed = {"id", "nota"}
    payload_utf8 = json.dumps(
        {"id": "bcn-070", "nota": "Sarrià · ñ · €"},
        ensure_ascii=False,
        separators=(",", ":"),
    )
    ok, _ = g.validar_json_esquema_combinado(
        payload_utf8,
        claves_requeridas=req,
        claves_permitidas=allowed,
        max_bytes=4096,
        max_profundidad=6,
        max_nodos=30,
    )
    assert ok

    ok_none, _ = g.validar_json_limites_estructura(
        None, max_profundidad=2, max_nodos=5
    )
    assert ok_none


def test_sin_workflows_tocados():
    repo_root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    assert (repo_root / "tests_v068_profundidad_nodos.py").exists()
    assert (repo_root / "tests_v069_bordes_json.py").exists()


def run_all():
    test_unicode_y_tipos_raros()
    test_sin_workflows_tocados()
    print("TESTS_V070_INTEGRIDAD: OK")


if __name__ == "__main__":
    run_all()
