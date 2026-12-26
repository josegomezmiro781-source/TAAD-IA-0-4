from pathlib import Path
import subprocess

def verify_chain():
    root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    st_path = root / "verify_clean_status_v090.py"
    ns = {"__name__": "__main__", "__file__": str(st_path)}
    exec(compile(st_path.read_text(encoding="utf-8"), str(st_path), "exec"), ns)

    expected_tags = ["v0.8.5", "v0.8.6", "v0.8.7", "v0.8.8", "v0.8.9", "v0.9.0"]
    for tag in expected_tags:
        r = subprocess.run(
            ["git", "rev-parse", "-q", "--verify", f"refs/tags/{tag}"],
            cwd=root, capture_output=True, text=True, timeout=15,
        )
        assert r.returncode == 0, f"Falta etiqueta {tag}"

    r_head = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    print(f"VERIFY_RELEASE_CHAIN_V091: OK (tags={len(expected_tags)}, head={r_head.stdout.strip()})")

if __name__ == "__main__":
    verify_chain()
