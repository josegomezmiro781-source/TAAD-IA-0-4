from __future__ import annotations
from typing import Any

def validar_config(cfg: dict[str, Any]) -> dict[str, Any]:
    salida = dict(cfg)
    salida.setdefault("timeout_s", 5)
    salida.setdefault("reintentos", 1)
    if salida["timeout_s"] <= 0:
        raise ValueError("timeout_s debe ser positivo")
    return salida

def autoprueba() -> None:
    cfg = validar_config({})
    assert cfg["timeout_s"] == 5 and cfg["reintentos"] == 1
