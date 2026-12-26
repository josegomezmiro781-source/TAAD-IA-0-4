from pathlib import Path
import subprocess


def verify_tags():
    root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    esperadas = [
        "v0.6.8", "v0.6.9", "v0.7.0", "v0.7.1",
        "v0.7.2", "v0.7.3", "v0.7.4", "v0.7.5",
    ]
    r_tags = subprocess.run(
        ["git", "tag", "--list"],
        cwd=root,
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert r_tags.returncode == 0, r_tags.stderr
    presentes = set(r_tags.stdout.splitlines())
    faltan = [t for t in esperadas if t not in presentes]
    assert not faltan, f"Faltan etiquetas: {faltan}"

    r_wf = subprocess.run(
        ["git", "status", "--porcelain", "--", ".github/workflows"],
        cwd=root,
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert r_wf.returncode == 0 and not r_wf.stdout.strip(), f"Workflows sucios: {r_wf.stdout}"
    print("VERIFY_RELEASE_TAGS_V076: OK")


if __name__ == "__main__":
    verify_tags()
