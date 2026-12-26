from pathlib import Path
import subprocess

def verify_clean_status():
    root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    r_st = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    assert r_st.returncode == 0 and not r_st.stdout.strip(), f"Árbol no vacío: {r_st.stdout}"

    r_tag = subprocess.run(
        ["git", "rev-parse", "-q", "--verify", "refs/tags/v0.8.9"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    assert r_tag.returncode == 0, "Falta etiqueta v0.8.9"

    r_wf = subprocess.run(
        ["git", "log", "--oneline", "v0.6.8..HEAD", "--", ".github/workflows"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    assert r_wf.returncode == 0 and not r_wf.stdout.strip(), f"Workflows tocados: {r_wf.stdout}"

    r_head = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    print(f"VERIFY_CLEAN_STATUS_V090: OK (head={r_head.stdout.strip()})")

if __name__ == "__main__":
    verify_clean_status()
