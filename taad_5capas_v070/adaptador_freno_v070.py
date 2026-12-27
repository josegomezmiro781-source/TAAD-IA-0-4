from collections import deque
import random
from typing import Tuple

from .taad_nucleo_v070 import EstadoRegimen, NucleoTAAD


class AdaptadorFrenoTAAD:
    def __init__(
        self,
        nucleo: NucleoTAAD,
        retardo_pasos: int = 2,
        ruido_std: float = 0.01,
        semilla: int = 42,
    ) -> None:
        self.nucleo = nucleo
        self.retardo_pasos = max(0, int(retardo_pasos))
        self.ruido_std = float(ruido_std)
        self.rng = random.Random(semilla)
        self.cola = deque([0.0] * self.retardo_pasos, maxlen=max(1, self.retardo_pasos))

    def paso_frenado(self, comando: float, freno_max: float = 1.0) -> Tuple[float, EstadoRegimen]:
        estado = self.nucleo.paso()
        escala = 0.5 if estado.regimen == "degradado" else 1.0
        ruido = self.rng.gauss(0.0, self.ruido_std) if self.ruido_std > 0.0 else 0.0
        objetivo = max(0.0, min(float(freno_max), (float(comando) + ruido) * escala))

        if self.retardo_pasos == 0:
            salida = objetivo
        else:
            salida = self.cola[0]
            self.cola.append(objetivo)
        return round(salida, 6), estado
