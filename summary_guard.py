"""
summary_guard.py
Resumen estadístico determinista para secuencias de ReportePipeline (Python 3 puro).
"""

from dataclasses import dataclass
from typing import Iterable
from pipeline_guard import ReportePipeline


@dataclass(frozen=True)
class ResumenPipeline:
    total_ciclos: int
    ciclos_saturados: int
    esquemas_invalidos: int
    rearme_maximo: int
    ultimo_valor_salida: float | None
    conteo_estados_agplavix: dict[str, int]


def resumir_reportes(reportes: Iterable[ReportePipeline]) -> ResumenPipeline:
    lista = list(reportes)
    if not lista:
        return ResumenPipeline(
            total_ciclos=0,
            ciclos_saturados=0,
            esquemas_invalidos=0,
            rearme_maximo=0,
            ultimo_valor_salida=None,
            conteo_estados_agplavix={},
        )
    conteo: dict[str, int] = {}
    saturados = 0
    invalidos = 0
    rearme_max = 0
    for r in lista:
        if r.saturado:
            saturados += 1
        if not r.esquema_valido:
            invalidos += 1
        if r.rearme_pendiente > rearme_max:
            rearme_max = r.rearme_pendiente
        estado = r.estado_agplavix
        conteo[estado] = conteo.get(estado, 0) + 1
    return ResumenPipeline(
        total_ciclos=len(lista),
        ciclos_saturados=saturados,
        esquemas_invalidos=invalidos,
        rearme_maximo=rearme_max,
        ultimo_valor_salida=lista[-1].valor_salida,
        conteo_estados_agplavix=conteo,
    )
