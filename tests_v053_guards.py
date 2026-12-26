import json
import tempfile
from pathlib import Path
import ci_guard as g

def run_all():
    with tempfile.TemporaryDirectory() as td:
        p = Path(td)
        bom = p / "bom.json"
        bom.write_bytes(b"\xef\xbb\xbf" + json.dumps({"ok": True}).encode("utf-8"))
        ok, data = g.validar_json_robusto(bom, campos_requeridos=("ok",))
        assert ok and data == {"ok": True}

        grande = p / "grande.json"
        grande.write_text("{" + ("a" * 200) + "}", encoding="utf-8")
        ok, msg = g.validar_json_robusto(grande, max_bytes=50)
        assert not ok and "excede limite" in msg

        inval = p / "latin1.json"
        inval.write_bytes(b"\xff\xfe\x00")
        ok, msg = g.validar_json_robusto(inval)
        assert not ok and "decodificando" in msg

    print("TESTS_V053: OK")

if __name__ == "__main__":
    run_all()
