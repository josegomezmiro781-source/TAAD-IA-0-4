import json
import tempfile
from pathlib import Path
import ci_guard as g

def run_all():
    ok, msg = g.validar_ruta_objetivo("/content/_no_existe_taad_xyz")
    assert not ok and "Ruta inexistente" in msg

    with tempfile.TemporaryDirectory() as td:
        p = Path(td)
        vacio = p / "vacio.json"
        vacio.write_text("", encoding="utf-8")
        ok, msg = g.validar_campos_json_seguro(vacio)
        assert not ok and "JSON vacío" in msg

        roto = p / "roto.json"
        roto.write_text("{bad", encoding="utf-8")
        ok, msg = g.validar_campos_json_seguro(roto)
        assert not ok and "JSON malformado" in msg

        lista = p / "lista.json"
        lista.write_text("[1, 2]", encoding="utf-8")
        ok, msg = g.validar_campos_json_seguro(lista)
        assert not ok and "raíz no es objeto" in msg

        bueno = p / "ok.json"
        bueno.write_text(json.dumps({"a": 1, "b": 2}), encoding="utf-8")
        ok, msg = g.validar_campos_json_seguro(bueno, ("a", "c"))
        assert not ok and "Faltan campos" in msg

        ok, data = g.validar_campos_json_seguro(bueno, ("a", "b"))
        assert ok and data == {"a": 1, "b": 2}

    print("TESTS_V052: OK")

if __name__ == "__main__":
    run_all()
