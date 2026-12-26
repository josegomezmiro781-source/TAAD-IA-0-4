from pathlib import Path
import re
import subprocess

def verify_summary_v096():
    root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    for script in (
        "verify_clean_status_v090.py",
        "verify_release_chain_v091.py",
        "verify_release_notes_v092.py",
    ):
        p = root / script
        ns = {"__name__": "__main__", "__file__": str(p)}
        exec(compile(p.read_text(encoding="utf-8"), str(p), "exec"), ns)

    r_msg = subprocess.run(
        ["git", "log", "-n", "1", "--pretty=%s"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    msg = r_msg.stdout.strip()
    assert r_msg.returncode == 0 and re.search(r"\bv0\.\d+\.\d+\b", msg), f"Mensaje inesperado: {msg}"

    r_desc = subprocess.run(
        ["git", "describe", "--tags", "--abbrev=0"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    last_tag = r_desc.stdout.strip()
    assert r_desc.returncode == 0 and last_tag in ("v0.9.5", "v0.9.6"), f"Etiqueta inesperada: {last_tag}"

    r_tags = subprocess.run(
        ["git", "tag", "--list", "v0.8.*", "v0.9.*"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    tags = [t for t in r_tags.stdout.splitlines() if t.strip()]

    r_head = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    print(f"VERIFY_RELEASE_SUMMARY_V096: OK (head={r_head.stdout.strip()}, tag={last_tag}, tags_08_09={len(tags)})")

if __name__ == "__main__":
    verify_summary_v096()
