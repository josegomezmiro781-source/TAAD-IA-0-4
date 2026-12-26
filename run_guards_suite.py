from pathlib import Path
import sys
import ci_guard as g

sys.modules["ci_guard"] = g


def run_suite():
    root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    suites = [
        "tests_v068_profundidad_nodos.py",
        "tests_v069_bordes_json.py",
        "tests_v070_integridad_repo.py",
    ]
    for name in suites:
        path = root / name
        ns = {"__name__": "__main__", "__file__": str(path)}
        exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), ns)
    print("SUITE_V071_ALL_OK")


if __name__ == "__main__":
    run_suite()
