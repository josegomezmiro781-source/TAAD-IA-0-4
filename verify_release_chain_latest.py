from pathlib import Path
import re
import subprocess

def verify_latest():
    root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    r_status = subprocess.run(["git", "status", "--porcelain"], cwd=root, capture_output=True, text=True, timeout=15)
    assert r_status.returncode == 0 and not r_status.stdout.strip(), f"Árbol sucio: {r_status.stdout}"

    r_wf = subprocess.run(
        ["git", "log", "--oneline", "v0.6.8..HEAD", "--", ".github/workflows"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    assert r_wf.returncode == 0 and not r_wf.stdout.strip(), f"Workflows tocados: {r_wf.stdout}"

    r_tag = subprocess.run(["git", "describe", "--tags", "--abbrev=0"], cwd=root, capture_output=True, text=True, timeout=15)
    tag = r_tag.stdout.strip()
    assert r_tag.returncode == 0 and re.fullmatch(r"v\d+\.\d+\.\d+", tag), f"Tag inválida: {tag}"

    for name in ("verify_clean_status_v090.py", "verify_release_chain_v091.py", "verify_release_notes_v092.py", "verify_release_summary_v102.py"):
        p = root / name
        assert p.exists() and p.stat().st_size > 0, f"Falta {name}"

    r_head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=root, capture_output=True, text=True, timeout=15)
    print(f"VERIFY_RELEASE_CHAIN_LATEST: OK (head={r_head.stdout.strip()}, tag={tag}, workflows=untouched)")

if __name__ == "__main__":
    verify_latest()
