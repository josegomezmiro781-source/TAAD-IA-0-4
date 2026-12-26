from pathlib import Path
import subprocess
import sys
import ci_guard as g

sys.modules["ci_guard"] = g


def summarize_release():
    root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    wf_check = root / "verify_workflows_untouched.py"
    ns = {"__name__": "__main__", "__file__": str(wf_check)}
    exec(compile(wf_check.read_text(encoding="utf-8"), str(wf_check), "exec"), ns)

    r_head = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    r_tags = subprocess.run(
        ["git", "tag", "--list", "v0.6.*", "v0.7.*"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    head = r_head.stdout.strip()
    tags = [t for t in r_tags.stdout.splitlines() if t.strip()]
    print(f"SUMMARIZE_GUARDS_RELEASE_V080: OK (head={head}, tags={len(tags)})")


if __name__ == "__main__":
    summarize_release()
