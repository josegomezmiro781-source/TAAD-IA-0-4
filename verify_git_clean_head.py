from pathlib import Path
import subprocess

def verify_clean_head():
    root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    r_head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=root, capture_output=True, text=True, timeout=15)
    assert r_head.returncode == 0, r_head.stderr
    r_st = subprocess.run(["git", "status", "--porcelain"], cwd=root, capture_output=True, text=True, timeout=15)
    assert r_st.returncode == 0, r_st.stderr
    bloqueos = [l for l in r_st.stdout.splitlines() if "__pycache__" not in l]
    assert not bloqueos, f"Cambios sin commitear: {bloqueos}"
    r_wf = subprocess.run(["git", "log", "--oneline", "v0.6.8..HEAD", "--", ".github/workflows"], cwd=root, capture_output=True, text=True, timeout=15)
    assert r_wf.returncode == 0 and not r_wf.stdout.strip(), f"Workflows tocados: {r_wf.stdout}"
    print(f"VERIFY_GIT_CLEAN_HEAD_V088: OK (head={r_head.stdout.strip()})")

if __name__ == "__main__":
    verify_clean_head()
