import tempfile
from pathlib import Path
import ci_guard as g

def run_all():
    with tempfile.TemporaryDirectory() as td:
        base = Path(td)
        ok_file = base / "config.json"
        ok_file.write_text("{}", encoding="utf-8")

        ok, resolved = g.validar_ruta_contenida(ok_file, base)
        assert ok and resolved == ok_file.resolve()

        ok, msg = g.validar_ruta_contenida(base / ".." / "escape.json", base)
        assert not ok and "fuera de base" in msg

        ok, msg = g.validar_ruta_contenida(base / "falta.json", base)
        assert not ok and "inexistente" in msg

    print("TESTS_V054: OK")

if __name__ == "__main__":
    run_all()
