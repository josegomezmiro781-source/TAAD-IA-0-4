"""
pipeline_guard.py
Encadenado determinista de SchemaGuard, AcopladixGuard y AgplavixGuard (Python 3 puro).
"""

from dataclasses import dataclass
from acopladix_guard import AcopladixGuard
from agplavix_guard import AgplavixGuard
from schema_guard import SchemaGuard


@dataclass(frozen=True)
class ReportePipeline:
    valor_salida: float
    estado_acopladix: str
    estado_agplavix: str
    saturado: bool
    rearme_pendiente: int
    esquema_valido: bool = True
    motivo_esquema: str = 'OK'


class PipelineGuard:
    def __init__(
        self,
        limite_min: float = -50.0,
        limite_max: float = 50.0,
        paso_max: float = 10.0,
        confirmaciones_rearme: int = 2,
        ventana_historial: int = 5,
        validar_esquema: bool = True,
    ) -> None:
        self.validar_esquema = validar_esquema
        self.schema = SchemaGuard(min_permitido=limite_min, max_permitido=limite_max)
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
        esquema_valido = True
        motivo_esquema = 'OK'
        entrada_guard = valor
        if self.validar_esquema:
            rep_eq = self.schema.validar(valor)
            esquema_valido = rep_eq.valido
            motivo_esquema = rep_eq.motivo
            if not rep_eq.valido:
                entrada_guard = float('nan')
        r_ac = self.acopladix.estabilizar(entrada_guard)
        entrada_ag = r_ac.valor_salida if r_ac.estado != 'PROTEGIDO' else entrada_guard
        r_ag = self.agplavix.estabilizar(entrada_ag)
        return ReportePipeline(
            valor_salida=r_ag.valor_salida,
            estado_acopladix=r_ac.estado,
            estado_agplavix=r_ag.estado,
            saturado=bool(r_ac.saturado or r_ag.saturado),
            rearme_pendiente=max(r_ac.ciclos_restantes_rearme, r_ag.ciclos_restantes_rearme),
            esquema_valido=esquema_valido,
            motivo_esquema=motivo_esquema,
        )
