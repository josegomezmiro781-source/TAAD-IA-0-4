from collections import deque
from dataclasses import dataclass
import math
import random
from typing import Any, Dict, Tuple

from .taad_nucleo_v070 import EstadoRegimen, NucleoTAAD


@dataclass(frozen=True)
class SalidaCincoCapas:
    comando_final: float
    freno_final: float
    estado: EstadoRegimen
    capas_ok: Tuple[bool, bool, bool, bool, bool]


class PipelineCincoCapasTAAD:
    def __init__(
        self,
        nucleo: NucleoTAAD | None = None,
        retardo_pasos: int = 2,
        ruido_std: float = 0.01,
        semilla: int = 42,
        limite_cmd: float = 1.0,
        limite_freno: float = 1.0,
    ) -> None:
        self.nucleo = nucleo if nucleo is not None else NucleoTAAD()
        self.retardo_pasos = max(0, int(retardo_pasos))
        self.ruido_std = float(ruido_std)
        self.rng = random.Random(semilla)
        self.limite_cmd = float(limite_cmd)
        self.limite_freno = float(limite_freno)
        self.cola_cmd = deque([0.0] * self.retardo_pasos, maxlen=max(1, self.retardo_pasos))
        self.cola_freno = deque([0.0] * self.retardo_pasos, maxlen=max(1, self.retardo_pasos))
        self.prev_error = 0.0

    def _capa1_entrada(self, paquete: Dict[str, Any]) -> Tuple[float, float, float, bool]:
        if not isinstance(paquete, dict):
            return 0.0, 0.0, 0.0, False
        cmd = paquete.get("cmd", 0.0)
        freno = paquete.get("freno", 0.0)
        vel = paquete.get("vel_rel", 0.0)
        for v in (cmd, freno, vel):
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(float(v)):
                return 0.0, 0.0, 0.0, False
        return float(cmd), float(freno), float(vel), True

    def paso(self, paquete: Dict[str, Any], kp: float = 1.0, kd: float = 0.1) -> SalidaCincoCapas:
        cmd, freno, vel, c1 = self._capa1_entrada(paquete)
        estado = self.nucleo.paso()
        c2 = estado.regimen in ("normal", "degradado")

        escala = 0.5 if estado.regimen == "degradado" else 1.0
        derivada = cmd - self.prev_error
        self.prev_error = cmd
        pd_cmd = (kp * cmd - kd * vel + 0.05 * derivada) * escala
        pd_freno = freno * escala
        c3 = math.isfinite(pd_cmd) and math.isfinite(pd_freno)

        ruido = self.rng.gauss(0.0, self.ruido_std) if self.ruido_std > 0.0 else 0.0
        if self.retardo_pasos == 0:
            r_cmd, r_freno = pd_cmd + ruido, pd_freno + ruido
        else:
            r_cmd = self.cola_cmd[0]
            r_freno = self.cola_freno[0]
            self.cola_cmd.append(pd_cmd + ruido)
            self.cola_freno.append(pd_freno + ruido)
        c4 = math.isfinite(r_cmd) and math.isfinite(r_freno)

        out_cmd = max(-self.limite_cmd, min(self.limite_cmd, r_cmd))
        out_freno = max(0.0, min(self.limite_freno, r_freno))
        c5 = (-self.limite_cmd <= out_cmd <= self.limite_cmd) and (0.0 <= out_freno <= self.limite_freno)

        return SalidaCincoCapas(
            comando_final=round(out_cmd, 6),
            freno_final=round(out_freno, 6),
            estado=estado,
            capas_ok=(c1, c2, c3, c4, c5),
        )
