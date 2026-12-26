from pathlib import Path
import subprocess


def check_health():
    root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    requeridos = [
        "ci_guard.py",
        "tests_v068_profundidad_nodos.py",
        "tests_v069_bordes_json.py",
        "tests_v070_integridad_repo.py",
        "run_guards_suite.py",
    ]
    faltan = [f for f in requeridos if not (root / f).exists()]
    assert not faltan, f"Faltan archivos: {faltan}"

    r = subprocess.run(
        ["git", "status", "--porcelain", "--", ".github/workflows"],
        cwd=root,
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert r.returncode == 0 and not r.stdout.strip(), f"Workflows sucios: {r.stdout}"
    print("CHECK_GUARDS_HEALTH: OK")


if __name__ == "__main__":
    check_health()
