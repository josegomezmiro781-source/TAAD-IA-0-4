"""
schema_guard.py
Validación determinista de esquema y finitud antes del pipeline (Python 3 puro).
"""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class ReporteEsquema:
    valido: bool
    valor: float | None
    motivo: str


class SchemaGuard:
    def __init__(self, min_permitido: float | None = None, max_permitido: float | None = None) -> None:
        self.min_permitido = min_permitido
        self.max_permitido = max_permitido

    def validar(self, valor) -> ReporteEsquema:
        if isinstance(valor, bool) or not isinstance(valor, (int, float)):
            return ReporteEsquema(False, None, 'TIPO_INVALIDO')
        numero = float(valor)
        if not math.isfinite(numero):
            return ReporteEsquema(False, None, 'NO_FINITO')
        if self.min_permitido is not None and numero < self.min_permitido:
            return ReporteEsquema(False, None, 'BAJO_MINIMO')
        if self.max_permitido is not None and numero > self.max_permitido:
            return ReporteEsquema(False, None, 'SOBRE_MAXIMO')
        return ReporteEsquema(True, numero, 'OK')
