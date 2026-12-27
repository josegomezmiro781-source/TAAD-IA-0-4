from collections import deque
import math
import random
from typing import Tuple


class BufferRetardo:
    def __init__(self, retardo_pasos: int = 2, ruido_std: float = 0.01, semilla: int = 42) -> None:
        self.retardo_pasos = max(0, int(retardo_pasos))
        self.ruido_std = float(ruido_std)
        self.rng = random.Random(semilla)
        self.cola_cmd = deque([0.0] * self.retardo_pasos, maxlen=max(1, self.retardo_pasos))
        self.cola_freno = deque([0.0] * self.retardo_pasos, maxlen=max(1, self.retardo_pasos))

    def paso(self, cmd: float, freno: float) -> Tuple[float, float, bool]:
        ruido = self.rng.gauss(0.0, self.ruido_std) if self.ruido_std > 0.0 else 0.0
        entrada_cmd = float(cmd) + ruido
        entrada_freno = float(freno) + ruido

        if self.retardo_pasos == 0:
            out_cmd, out_freno = entrada_cmd, entrada_freno
        else:
            out_cmd = self.cola_cmd[0]
            out_freno = self.cola_freno[0]
            self.cola_cmd.append(entrada_cmd)
            self.cola_freno.append(entrada_freno)

        ok = math.isfinite(out_cmd) and math.isfinite(out_freno)
        return round(out_cmd, 6), round(out_freno, 6), ok
