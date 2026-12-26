"""
pipeline_guard.py
Encadenado determinista de AcopladixGuard y AgplavixGuard (Python 3 puro).
"""

from dataclasses import dataclass
from acopladix_guard import AcopladixGuard
from agplavix_guard import AgplavixGuard


@dataclass(frozen=True)
class ReportePipeline:
    valor_salida: float
    estado_acopladix: str
    estado_agplavix: str
    saturado: bool
    rearme_pendiente: int


class PipelineGuard:
    def __init__(
        self,
        limite_min: float = -50.0,
        limite_max: float = 50.0,
        paso_max: float = 10.0,
        confirmaciones_rearme: int = 2,
        ventana_historial: int = 5,
    ) -> None:
        self.acopladix = AcopladixGuard(
            limite_min=limite_min,
            limite_max=limite_max,
            paso_max=paso_max,
            confirmaciones_rearme=confirmaciones_rearme,
        )
        self.agplavix = AgplavixGuard(
            limite_min=limite_min,
            limite_max=limite_max,
            paso_max=paso_max,
            confirmaciones_rearme=confirmaciones_rearme,
            ventana_historial=ventana_historial,
        )

    def procesar(self, valor) -> ReportePipeline:
        r_ac = self.acopladix.estabilizar(valor)
        entrada_ag = r_ac.valor_salida if r_ac.estado != 'PROTEGIDO' else valor
        r_ag = self.agplavix.estabilizar(entrada_ag)
        return ReportePipeline(
            valor_salida=r_ag.valor_salida,
            estado_acopladix=r_ac.estado,
            estado_agplavix=r_ag.estado,
            saturado=bool(r_ac.saturado or r_ag.saturado),
            rearme_pendiente=max(r_ac.ciclos_restantes_rearme, r_ag.ciclos_restantes_rearme),
        )
