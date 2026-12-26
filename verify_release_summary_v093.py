from pathlib import Path
import subprocess

def verify_summary():
    root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    notes_path = root / "verify_release_notes_v092.py"
    ns = {"__name__": "__main__", "__file__": str(notes_path)}
    exec(compile(notes_path.read_text(encoding="utf-8"), str(notes_path), "exec"), ns)

    r_msg = subprocess.run(
        ["git", "log", "-n", "1", "--pretty=%s"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    assert r_msg.returncode == 0 and "v0.9.2" in r_msg.stdout, f"Mensaje inesperado: {r_msg.stdout}"

    r_tags = subprocess.run(
        ["git", "tag", "--list", "v0.8.*", "v0.9.*"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    tags = [t for t in r_tags.stdout.splitlines() if t.strip()]

    r_head = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    print(f"VERIFY_RELEASE_SUMMARY_V093: OK (head={r_head.stdout.strip()}, tags_08_09={len(tags)})")

if __name__ == "__main__":
    verify_summary()
