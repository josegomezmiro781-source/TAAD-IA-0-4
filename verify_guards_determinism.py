from pathlib import Path
import subprocess
import sys
import ci_guard as g

sys.modules["ci_guard"] = g


def verify_determinism():
    root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    target = root / "audit_repo_snapshot.py"
    for _ in range(2):
        ns = {"__name__": "__main__", "__file__": str(target)}
        exec(compile(target.read_text(encoding="utf-8"), str(target), "exec"), ns)

    r_status = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=root,
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert r_status.returncode == 0, r_status.stderr
    sucias = [
        line for line in r_status.stdout.splitlines()
        if "__pycache__" not in line and not line.startswith("A  ")
    ]
    assert not sucias, f"Árbol sucio: {sucias}"
    print("VERIFY_GUARDS_DETERMINISM_V078: OK")


if __name__ == "__main__":
    verify_determinism()
