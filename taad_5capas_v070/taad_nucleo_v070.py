from dataclasses import dataclass


@dataclass(frozen=True)
class EstadoRegimen:
    valor: float
    regimen: str
    saturado: bool


class NucleoTAAD:
    def __init__(
        self,
        umbral_degradado: float = 0.40,
        paso_normal: float = 0.08,
        paso_degradado: float = 0.04,
        limite_max: float = 1.0,
    ) -> None:
        self.umbral_degradado = float(umbral_degradado)
        self.paso_normal = float(paso_normal)
        self.paso_degradado = float(paso_degradado)
        self.limite_max = float(limite_max)
        self.valor_actual = 0.0

    def paso(self, objetivo: float | None = None) -> EstadoRegimen:
        regimen = "degradado" if self.valor_actual >= self.umbral_degradado else "normal"
        delta = self.paso_degradado if regimen == "degradado" else self.paso_normal
        candidato = self.valor_actual + delta
        if objetivo is not None:
            candidato = min(candidato, float(objetivo))
        saturado = candidato > self.limite_max
        self.valor_actual = max(0.0, min(self.limite_max, candidato))
        regimen_post = "degradado" if self.valor_actual >= self.umbral_degradado else "normal"
        return EstadoRegimen(valor=round(self.valor_actual, 6), regimen=regimen_post, saturado=saturado)
