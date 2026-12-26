"""
agplavix_guard.py
Módulo determinista de protección y estabilización en Python 3 puro (sin dependencias externas).
"""

from collections import deque
from dataclasses import dataclass
import math
from typing import Deque, Literal

EstadoGuard = Literal["OK", "ESTABILIZADO", "PROTEGIDO", "REARMANDO"]


@dataclass(frozen=True)
class ResultadoAgplavix:
    valor_salida: float
    estado: EstadoGuard
    saturado: bool
    ciclos_restantes_rearme: int
    motivo: str


class AgplavixGuard:
    def __init__(
        self,
        limite_min: float = -50.0,
        limite_max: float = 50.0,
        paso_max: float = 10.0,
        confirmaciones_rearme: int = 2,
        ventana_historial: int = 5,
        valor_inicial: float = 0.0,
    ) -> None:
        if limite_min >= limite_max:
            raise ValueError("limite_min debe ser menor que limite_max")
        if paso_max <= 0:
            raise ValueError("paso_max debe ser mayor que 0")
        if confirmaciones_rearme < 0:
            raise ValueError("confirmaciones_rearme no puede ser negativo")
        if ventana_historial < 1:
            raise ValueError("ventana_historial debe ser al menos 1")

        self.limite_min = float(limite_min)
        self.limite_max = float(limite_max)
        self.paso_max = float(paso_max)
        self.confirmaciones_rearme = int(confirmaciones_rearme)
        self._ultimo_valor = float(valor_inicial)
        self._historial: Deque[float] = deque(maxlen=int(ventana_historial))
        self._estado: EstadoGuard = "OK"
        self._ciclos_rearme = 0
        self._inicializado = False

    @property
    def estado(self) -> EstadoGuard:
        return self._estado

    def forzar_rearme(self) -> None:
        if self.confirmaciones_rearme == 0:
            self._estado = "OK"
            self._ciclos_rearme = 0
        else:
            self._estado = "REARMANDO"
            self._ciclos_rearme = self.confirmaciones_rearme

    def _es_numero_valido(self, valor: object) -> bool:
        if isinstance(valor, bool) or not isinstance(valor, (int, float)):
            return False
        return math.isfinite(float(valor))

    def estabilizar(self, entrada: float) -> ResultadoAgplavix:
        if not self._es_numero_valido(entrada):
            self._estado = "PROTEGIDO"
            self._ciclos_rearme = self.confirmaciones_rearme
            return ResultadoAgplavix(
                valor_salida=self._ultimo_valor,
                estado=self._estado,
                saturado=True,
                ciclos_restantes_rearme=self._ciclos_rearme,
                motivo="ENTRADA_NO_FINITA",
            )

        valor = float(entrada)

        if self._estado == "PROTEGIDO":
            if self.confirmaciones_rearme == 0:
                self._estado = "OK"
                self._ciclos_rearme = 0
            else:
                self._estado = "REARMANDO"
                self._ciclos_rearme = self.confirmaciones_rearme

        if self._estado == "REARMANDO":
            if self._ciclos_rearme > 1:
                self._ciclos_rearme -= 1
                self._historial.append(self._ultimo_valor)
                return ResultadoAgplavix(
                    valor_salida=self._ultimo_valor,
                    estado="REARMANDO",
                    saturado=False,
                    ciclos_restantes_rearme=self._ciclos_rearme,
                    motivo="CONFIRMACION_PENDIENTE",
                )
            if self._ciclos_rearme == 1:
                self._ciclos_rearme = 0
                self._historial.append(self._ultimo_valor)
                return ResultadoAgplavix(
                    valor_salida=self._ultimo_valor,
                    estado="REARMANDO",
                    saturado=False,
                    ciclos_restantes_rearme=0,
                    motivo="ULTIMA_CONFIRMACION",
                )
            self._estado = "OK"

        if not self._inicializado:
            candidato = valor
            self._inicializado = True
        else:
            delta = valor - self._ultimo_valor
            if abs(delta) > self.paso_max:
                candidato = self._ultimo_valor + math.copysign(self.paso_max, delta)
            else:
                candidato = valor

        saturado = False
        if candidato < self.limite_min:
            candidato = self.limite_min
            saturado = True
        elif candidato > self.limite_max:
            candidato = self.limite_max
            saturado = True

        cambio_aplicado = candidato != valor
        self._ultimo_valor = candidato
        self._historial.append(candidato)

        estado_salida: EstadoGuard = "ESTABILIZADO" if (saturado or cambio_aplicado) else "OK"
        self._estado = estado_salida
        motivo = "SATURADO_O_LIMITADO" if estado_salida == "ESTABILIZADO" else "NOMINAL"

        return ResultadoAgplavix(
            valor_salida=candidato,
            estado=estado_salida,
            saturado=saturado,
            ciclos_restantes_rearme=0,
            motivo=motivo,
        )
