from pathlib import Path
import sys
import ci_guard as g

sys.modules["ci_guard"] = g


def run_all_checks():
    root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    for name in ("check_guards_health.py", "run_guards_suite.py"):
        path = root / name
        ns = {"__name__": "__main__", "__file__": str(path)}
        exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), ns)
    print("ALL_CHECKS_V073_OK")


if __name__ == "__main__":
    run_all_checks()
