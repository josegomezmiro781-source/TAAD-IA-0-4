from dataclasses import dataclass


@dataclass(frozen=True)
class DecisionRegimen:
    regimen: str
    escala: float
    umbral: float


def evaluar_regimen(
    valor_actual: float,
    umbral_degradado: float = 0.40,
    escala_normal: float = 1.0,
    escala_degradado: float = 0.5,
) -> DecisionRegimen:
    umbral = float(umbral_degradado)
    if float(valor_actual) >= umbral:
        return DecisionRegimen(regimen="degradado", escala=float(escala_degradado), umbral=umbral)
    return DecisionRegimen(regimen="normal", escala=float(escala_normal), umbral=umbral)
