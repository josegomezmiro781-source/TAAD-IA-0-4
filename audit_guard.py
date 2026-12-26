"""
audit_guard.py
Verificación de integridad SHA-256 para archivos de traza y reportes (Python 3 puro).
"""

import hashlib
from pathlib import Path


def calcular_sha256(ruta: str | Path) -> str:
    archivo = Path(ruta)
    h = hashlib.sha256()
    with archivo.open('rb') as f:
        for bloque in iter(lambda: f.read(65536), b''):
            h.update(bloque)
    return h.hexdigest()


def verificar_sha256(ruta: str | Path, digest_esperado: str) -> bool:
    actual = calcular_sha256(ruta)
    return actual.lower() == digest_esperado.strip().lower()
