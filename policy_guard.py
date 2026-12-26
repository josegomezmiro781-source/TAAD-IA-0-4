"""
policy_guard.py
Perfiles de política deterministas para instanciar PipelineGuard (Python 3 puro).
"""

from dataclasses import dataclass
from pipeline_guard import PipelineGuard


@dataclass(frozen=True)
class PoliticaGuard:
    nombre: str
    limite_min: float
    limite_max: float
    paso_max: float
    confirmaciones_rearme: int
    ventana_historial: int
    validar_esquema: bool = True


POLITICAS: dict[str, PoliticaGuard] = {
    'ESTRICTO': PoliticaGuard('ESTRICTO', -25.0, 25.0, 5.0, 3, 5, True),
    'ESTANDAR': PoliticaGuard('ESTANDAR', -50.0, 50.0, 10.0, 2, 5, True),
    'TOLERANTE': PoliticaGuard('TOLERANTE', -100.0, 100.0, 20.0, 1, 8, True),
}


def crear_pipeline_desde_politica(nombre: str) -> PipelineGuard:
    clave = nombre.strip().upper()
    if clave not in POLITICAS:
        disponibles = ', '.join(sorted(POLITICAS))
        raise KeyError(f'Política desconocida: {nombre!r}. Disponibles: {disponibles}')
    pol = POLITICAS[clave]
    return PipelineGuard(
        limite_min=pol.limite_min,
        limite_max=pol.limite_max,
        paso_max=pol.paso_max,
        confirmaciones_rearme=pol.confirmaciones_rearme,
        ventana_historial=pol.ventana_historial,
        validar_esquema=pol.validar_esquema,
    )
