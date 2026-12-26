from pathlib import Path
import subprocess

def verify_summary_v094():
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
    assert r_msg.returncode == 0 and "v0.9.3" in r_msg.stdout, f"Mensaje inesperado: {r_msg.stdout}"

    r_prev_tag = subprocess.run(
        ["git", "rev-parse", "-q", "--verify", "refs/tags/v0.9.2"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    assert r_prev_tag.returncode == 0, "Falta etiqueta v0.9.2"

    r_tags = subprocess.run(
        ["git", "tag", "--list", "v0.8.*", "v0.9.*"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    tags = [t for t in r_tags.stdout.splitlines() if t.strip()]

    r_head = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    print(f"VERIFY_RELEASE_SUMMARY_V094: OK (head={r_head.stdout.strip()}, tags_08_09={len(tags)})")

if __name__ == "__main__":
    verify_summary_v094()
