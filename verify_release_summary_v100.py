from pathlib import Path
import subprocess

def verify_summary_v100():
    root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    prev = root / "verify_release_summary_v099.py"
    ns = {"__name__": "__main__", "__file__": str(prev)}
    exec(compile(prev.read_text(encoding="utf-8"), str(prev), "exec"), ns)

    note_v099 = root / "RELEASE_NOTES_v099.md"
    assert note_v099.exists() and note_v099.stat().st_size > 0, "Falta o está vacía RELEASE_NOTES_v099.md"

    r_desc = subprocess.run(
        ["git", "describe", "--tags", "--abbrev=0"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    last_tag = r_desc.stdout.strip()
    assert r_desc.returncode == 0 and last_tag in ("v0.9.9", "v1.0.0"), f"Etiqueta inesperada: {last_tag}"

    r_head = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    print(f"VERIFY_RELEASE_SUMMARY_V100: OK (head={r_head.stdout.strip()}, tag={last_tag}, workflows=untouched)")

if __name__ == "__main__":
    verify_summary_v100()
