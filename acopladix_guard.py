"""
acopladix_guard.py
Acopladix — Núcleo base de protección y estabilización determinista.
Autor: José Gómez Miró
Propósito: validar entradas, limitar saturaciones y exigir rearme tras fallo
en software (Python 3 puro, sin dependencias externas).
Versión: 0.2.0
"""

from dataclasses import dataclass
from typing import List


@dataclass
class GuardResult:
    valor_entrada: float
    valor_salida: float
    saturado: bool
    estado: str
    motivo: str
    ciclos_restantes_rearme: int


class AcopladixGuard:
    def __init__(
        self,
        limite_min: float = -100.0,
        limite_max: float = 100.0,
        paso_max: float = 15.0,
        confirmaciones_rearme: int = 2,
    ):
        self.limite_min = limite_min
        self.limite_max = limite_max
        self.paso_max = paso_max
        self.confirmaciones_rearme = max(1, confirmaciones_rearme)
        self._ultimo_valor = 0.0
        self._rearme_pendiente = 0
        self.historial: List[GuardResult] = []

    def _es_valido(self, valor: float) -> bool:
        return isinstance(valor, (int, float)) and valor == valor and valor not in (
            float("inf"),
            float("-inf"),
        )

    def forzar_rearme(self) -> None:
        self._rearme_pendiente = self.confirmaciones_rearme

    def estabilizar(self, valor: float) -> GuardResult:
        if not self._es_valido(valor):
            self._rearme_pendiente = self.confirmaciones_rearme
            res = GuardResult(
                valor_entrada=valor,
                valor_salida=self._ultimo_valor,
                saturado=True,
                estado="PROTEGIDO",
                motivo="Entrada no válida; rearme bloqueado",
                ciclos_restantes_rearme=self._rearme_pendiente,
            )
            self.historial.append(res)
            return res

        en_rearme = self._rearme_pendiente > 0
        if en_rearme:
            self._rearme_pendiente -= 1

        saturado = False
        motivos: List[str] = []
        candidato = float(valor)

        delta = candidato - self._ultimo_valor
        if abs(delta) > self.paso_max:
            candidato = self._ultimo_valor + (
                self.paso_max if delta > 0 else -self.paso_max
            )
            saturado = True
            motivos.append("paso_max")

        if candidato > self.limite_max:
            candidato = self.limite_max
            saturado = True
            motivos.append("limite_max")
        elif candidato < self.limite_min:
            candidato = self.limite_min
            saturado = True
            motivos.append("limite_min")

        self._ultimo_valor = candidato

        if saturado:
            estado = "REARMANDO" if en_rearme else "ESTABILIZADO"
            motivo = ", ".join(motivos)
        elif en_rearme:
            estado = "REARMANDO"
            motivo = "confirmando_rearme"
        else:
            estado = "OK"
            motivo = "dentro_de_rango"

        res = GuardResult(
            valor_entrada=valor,
            valor_salida=candidato,
            saturado=saturado,
            estado=estado,
            motivo=motivo,
            ciclos_restantes_rearme=self._rearme_pendiente,
        )
        self.historial.append(res)
        return res
