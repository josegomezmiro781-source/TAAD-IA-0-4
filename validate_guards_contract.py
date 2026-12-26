from pathlib import Path
import sys
import ci_guard as g

sys.modules["ci_guard"] = g


def validate_contract():
    root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    for fn in ("validar_json_limites_estructura", "validar_json_esquema_combinado"):
        assert callable(getattr(g, fn, None)), f"Falta {fn} en ci_guard"
    assert (root / "README_GUARDS.md").exists(), "Falta README_GUARDS.md"

    all_checks = root / "run_all_checks.py"
    ns = {"__name__": "__main__", "__file__": str(all_checks)}
    exec(compile(all_checks.read_text(encoding="utf-8"), str(all_checks), "exec"), ns)
    print("VALIDATE_GUARDS_CONTRACT_V075: OK")


if __name__ == "__main__":
    validate_contract()
