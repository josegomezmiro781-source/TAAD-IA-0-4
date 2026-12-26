from pathlib import Path
import sys
import ci_guard as g

sys.modules["ci_guard"] = g


def audit_snapshot():
    root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    for script in ("validate_guards_contract.py", "verify_release_tags.py"):
        path = root / script
        ns = {"__name__": "__main__", "__file__": str(path)}
        exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), ns)

    notas = sorted(p.name for p in root.glob("RELEASE_NOTES_v*.md"))
    assert len(notas) >= 9, f"Notas insuficientes: {notas}"
    print(f"AUDIT_REPO_SNAPSHOT_V077: OK ({len(notas)} release notes)")


if __name__ == "__main__":
    audit_snapshot()
