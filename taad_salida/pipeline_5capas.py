from typing import Any, Dict, Optional

from .capa_control import calcular_control
from .capa_entrada import validar_entrada
from .capa_regimen import evaluar_regimen
from .capa_retardo import BufferRetardo
from .capa_salida import construir_salida


class Pipeline5Capas:
    def __init__(
        self,
        retardo_pasos: int = 2,
        ruido_std: float = 0.01,
        semilla: int = 42,
        umbral_degradado: float = 0.40,
        kp: float = 1.0,
        kd: float = 0.1,
        limite_cmd: float = 1.0,
        limite_freno: float = 1.0,
    ) -> None:
        self.buffer = BufferRetardo(retardo_pasos=retardo_pasos, ruido_std=ruido_std, semilla=semilla)
        self.umbral_degradado = float(umbral_degradado)
        self.kp = float(kp)
        self.kd = float(kd)
        self.limite_cmd = float(limite_cmd)
        self.limite_freno = float(limite_freno)
        self.prev_error = 0.0
        self.paso_actual = 0

    def ejecutar_paso(self, paquete: Dict[str, Any], valor_regimen: Optional[float] = None) -> Dict[str, Any]:
        self.paso_actual += 1
        cmd, freno, vel_rel, valido = validar_entrada(paquete)
        if not valido:
            return construir_salida(
                paso=self.paso_actual,
                regimen="invalido",
                cmd_out=0.0,
                freno_out=0.0,
                ok=False,
                limite_cmd=self.limite_cmd,
                limite_freno=self.limite_freno,
            )

        indicador = abs(cmd) if valor_regimen is None else float(valor_regimen)
        decision = evaluar_regimen(indicador, umbral_degradado=self.umbral_degradado)

        cmd_ctrl, freno_ctrl, self.prev_error = calcular_control(
            cmd=cmd,
            freno=freno,
            vel_rel=vel_rel,
            escala=decision.escala,
            prev_error=self.prev_error,
            kp=self.kp,
            kd=self.kd,
            limite_cmd=self.limite_cmd,
            limite_freno=self.limite_freno,
        )

        cmd_ret, freno_ret, ok_ret = self.buffer.paso(cmd_ctrl, freno_ctrl)
        return construir_salida(
            paso=self.paso_actual,
            regimen=decision.regimen,
            cmd_out=cmd_ret,
            freno_out=freno_ret,
            ok=ok_ret,
            limite_cmd=self.limite_cmd,
            limite_freno=self.limite_freno,
        )
