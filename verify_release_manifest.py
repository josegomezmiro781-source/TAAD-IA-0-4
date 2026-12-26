from pathlib import Path

def verify_manifest():
    root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    notas = sorted(p.name for p in root.glob("RELEASE_NOTES_v*.md"))
    assert len(notas) >= 13, f"Notas insuficientes: {len(notas)}"
    assert (root / "RELEASE_NOTES_v0.8.1.md").exists(), "Falta RELEASE_NOTES_v0.8.1.md"
    print(f"VERIFY_RELEASE_MANIFEST_V081: OK ({len(notas)} notas presentes)")

if __name__ == "__main__":
    verify_manifest()
