from __future__ import annotations
from datetime import datetime, timezone

def formatear_evento(nivel: str, mensaje: str) -> str:
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return f"[{ts}] {nivel.upper()}: {mensaje}"

def autoprueba() -> None:
    linea = formatear_evento("info", "arranque ok")
    assert "INFO: arranque ok" in linea
