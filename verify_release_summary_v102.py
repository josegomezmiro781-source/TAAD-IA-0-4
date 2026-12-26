from pathlib import Path
import re
import subprocess

def verify_summary_v102():
    root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    for script in (
        "verify_clean_status_v090.py",
        "verify_release_chain_v091.py",
        "verify_release_notes_v092.py",
        "verify_release_summary_v098.py",
        "verify_release_summary_v099.py",
    ):
        p = root / script
        ns = {"__name__": "__main__", "__file__": str(p)}
        exec(compile(p.read_text(encoding="utf-8"), str(p), "exec"), ns)

    note_v101 = root / "RELEASE_NOTES_v101.md"
    assert note_v101.exists() and note_v101.stat().st_size > 0, "Falta o está vacía RELEASE_NOTES_v101.md"

    r_desc = subprocess.run(
        ["git", "describe", "--tags", "--abbrev=0"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    last_tag = r_desc.stdout.strip()
    assert r_desc.returncode == 0 and re.fullmatch(r"v\d+\.\d+\.\d+", last_tag), f"Etiqueta inválida: {last_tag}"

    r_wf = subprocess.run(
        ["git", "log", "--oneline", "v0.6.8..HEAD", "--", ".github/workflows"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    assert r_wf.returncode == 0 and not r_wf.stdout.strip(), f"Workflows tocados: {r_wf.stdout}"

    r_head = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    print(f"VERIFY_RELEASE_SUMMARY_V102: OK (head={r_head.stdout.strip()}, tag={last_tag}, workflows=untouched)")

if __name__ == "__main__":
    verify_summary_v102()
