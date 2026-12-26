from pathlib import Path
import subprocess

def verify_summary_v099():
    root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    prev = root / "verify_release_summary_v098.py"
    ns = {"__name__": "__main__", "__file__": str(prev)}
    exec(compile(prev.read_text(encoding="utf-8"), str(prev), "exec"), ns)

    note_v098 = root / "RELEASE_NOTES_v098.md"
    assert note_v098.exists() and note_v098.stat().st_size > 0, "Falta o está vacía RELEASE_NOTES_v098.md"

    r_wf = subprocess.run(
        ["git", "log", "--oneline", "v0.6.8..HEAD", "--", ".github/workflows"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    assert r_wf.returncode == 0 and not r_wf.stdout.strip(), f"Workflows tocados: {r_wf.stdout}"

    r_head = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    print(f"VERIFY_RELEASE_SUMMARY_V099: OK (head={r_head.stdout.strip()}, workflows=untouched)")

if __name__ == "__main__":
    verify_summary_v099()
