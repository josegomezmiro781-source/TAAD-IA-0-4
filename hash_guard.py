"""hash_guard.py - Verificación SHA-256 previa al empaquetado ZIP (Python 3 puro)."""
import hashlib
import json
from pathlib import Path

def sha256_archivo(ruta: str | Path) -> str:
    h = hashlib.sha256()
    with Path(ruta).open('rb') as f:
        for bloque in iter(lambda: f.read(65536), b''):
            h.update(bloque)
    return h.hexdigest()

def generar_manifiesto_sha256(directorio: str | Path, salida: str | Path | None = None) -> dict[str, str]:
    base = Path(directorio)
    destino = Path(salida) if salida is not None else (base / 'sha256.json')
    hashes: dict[str, str] = {}
    for p in sorted(base.iterdir()):
        if p.is_file() and p.name != destino.name:
            hashes[p.name] = sha256_archivo(p)
    destino.write_text(json.dumps(hashes, indent=2, sort_keys=True), encoding='utf-8')
    return hashes

def verificar_manifiesto_sha256(directorio: str | Path, manifiesto: str | Path | None = None) -> bool:
    base = Path(directorio)
    ruta_man = Path(manifiesto) if manifiesto is not None else (base / 'sha256.json')
    if not ruta_man.exists():
        return False
    esperados = json.loads(ruta_man.read_text(encoding='utf-8'))
    actuales = {p.name: sha256_archivo(p) for p in sorted(base.iterdir()) if p.is_file() and p.name != ruta_man.name}
    return actuales == esperados
