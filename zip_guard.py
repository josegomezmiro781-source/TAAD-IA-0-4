"""zip_guard.py - Empaquetado ZIP condicionado a integridad SHA-256 (Python 3 puro)."""
from pathlib import Path
import zipfile
from hash_guard import generar_manifiesto_sha256, verificar_manifiesto_sha256

def empaquetar_lote_zip(directorio: str | Path, zip_salida: str | Path, regenerar_manifiesto: bool = False) -> Path:
    base = Path(directorio)
    if regenerar_manifiesto:
        generar_manifiesto_sha256(base)
    if not verificar_manifiesto_sha256(base):
        raise ValueError(f'Manifiesto SHA-256 inválido o ausente en {base}')
    destino = Path(zip_salida)
    destino.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destino, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(base.iterdir()):
            if p.is_file():
                zf.write(p, arcname=p.name)
    return destino
