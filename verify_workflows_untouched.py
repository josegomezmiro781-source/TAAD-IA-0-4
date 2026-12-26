from pathlib import Path
import subprocess
import sys
import ci_guard as g

sys.modules["ci_guard"] = g


def verify_workflows():
    root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    det = root / "verify_guards_determinism.py"
    ns = {"__name__": "__main__", "__file__": str(det)}
    exec(compile(det.read_text(encoding="utf-8"), str(det), "exec"), ns)

    r_log = subprocess.run(
        ["git", "log", "--oneline", "v0.6.8..HEAD", "--", ".github/workflows"],
        cwd=root,
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert r_log.returncode == 0 and not r_log.stdout.strip(), f"Workflows tocados: {r_log.stdout}"
    print("VERIFY_WORKFLOWS_UNTOUCHED_V079: OK")


if __name__ == "__main__":
    verify_workflows()
