from pathlib import Path
import subprocess

def verify_notes():
    root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    chain_path = root / "verify_release_chain_v091.py"
    ns = {"__name__": "__main__", "__file__": str(chain_path)}
    exec(compile(chain_path.read_text(encoding="utf-8"), str(chain_path), "exec"), ns)

    expected_notes = [
        "RELEASE_NOTES_v085.md",
        "RELEASE_NOTES_v086.md",
        "RELEASE_NOTES_v087.md",
        "RELEASE_NOTES_v088.md",
        "RELEASE_NOTES_v089.md",
        "RELEASE_NOTES_v090.md",
        "RELEASE_NOTES_v091.md",
    ]
    faltan = [n for n in expected_notes if not (root / n).exists()]
    assert not faltan, f"Faltan notas: {faltan}"

    r_head = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        cwd=root, capture_output=True, text=True, timeout=15,
    )
    print(f"VERIFY_RELEASE_NOTES_V092: OK (notes={len(expected_notes)}, head={r_head.stdout.strip()})")

if __name__ == "__main__":
    verify_notes()
