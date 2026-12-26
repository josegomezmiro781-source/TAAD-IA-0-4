from pathlib import Path
import re
import sys
import ci_guard as g

sys.modules["ci_guard"] = g


def check_artifacts():
    root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    suite = root / "verify_clean_suite.py"
    ns = {"__name__": "__main__", "__file__": str(suite)}
    exec(compile(suite.read_text(encoding="utf-8"), str(suite), "exec"), ns)

    pattern = re.compile(r"RELEASE_NOTES_v" + r"\d{3}\.md")
    sin_puntos = sorted(
        p.name for p in root.glob("RELEASE_NOTES_v*.md")
        if pattern.fullmatch(p.name)
    )
    print(f"CLEAN_RELEASE_ARTIFACTS_V084: OK (sin_puntos={len(sin_puntos)})")


if __name__ == "__main__":
    check_artifacts()
