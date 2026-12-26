from pathlib import Path
import sys
import warnings
import ci_guard as g

sys.modules["ci_guard"] = g


def verify_no_warnings():
    root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    target = root / "clean_release_artifacts_check.py"
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        ns = {"__name__": "__main__", "__file__": str(target)}
        exec(compile(target.read_text(encoding="utf-8"), str(target), "exec"), ns)

    syntax_warns = [w for w in caught if issubclass(w.category, SyntaxWarning)]
    assert not syntax_warns, f"SyntaxWarning detectados: {syntax_warns}"
    print("VERIFY_NO_WARNINGS_SUITE_V085: OK")


if __name__ == "__main__":
    verify_no_warnings()
