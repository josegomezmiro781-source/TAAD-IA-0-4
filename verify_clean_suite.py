from pathlib import Path
import sys
import ci_guard as g

sys.modules["ci_guard"] = g


def verify_clean_suite():
    root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    scripts = [
        "check_guards_health.py",
        "run_guards_suite.py",
        "validate_guards_contract.py",
        "verify_release_tags.py",
        "verify_release_manifest.py",
    ]
    for name in scripts:
        path = root / name
        ns = {"__name__": "__main__", "__file__": str(path)}
        exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), ns)
    print("VERIFY_CLEAN_SUITE_V082: OK")


if __name__ == "__main__":
    verify_clean_suite()
