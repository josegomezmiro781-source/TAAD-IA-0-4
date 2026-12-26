"""
manifest_guard.py
Generación y verificación de manifiestos SHA-256 para trazas (Python 3 puro).
"""

import json
from pathlib import Path
from typing import Iterable
from audit_guard import calcular_sha256, verificar_sha256


def crear_manifiesto(archivos: Iterable[str | Path], salida: str | Path) -> Path:
    entradas = []
    for item in archivos:
        ruta = Path(item)
        entradas.append({
            'archivo': ruta.name,
            'bytes': ruta.stat().st_size,
            'sha256': calcular_sha256(ruta),
        })
    destino = Path(salida)
    destino.write_text(
        json.dumps({'archivos': entradas}, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8',
    )
    return destino


def verificar_manifiesto(manifiesto: str | Path, directorio_base: str | Path) -> bool:
    datos = json.loads(Path(manifiesto).read_text(encoding='utf-8'))
    base = Path(directorio_base)
    entradas = datos.get('archivos', [])
    if not entradas:
        return False
    for item in entradas:
        ruta = base / item['archivo']
        if not ruta.exists():
            return False
        if ruta.stat().st_size != item['bytes']:
            return False
        if not verificar_sha256(ruta, item['sha256']):
            return False
    return True
