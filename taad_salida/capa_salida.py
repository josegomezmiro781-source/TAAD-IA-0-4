import math
from typing import Any, Dict

from .estado_5capas import EstadoCapas


def construir_salida(
    paso: int,
    regimen: str,
    cmd_out: float,
    freno_out: float,
    ok: bool,
    limite_cmd: float = 1.0,
    limite_freno: float = 1.0,
) -> Dict[str, Any]:
    lim_cmd = abs(float(limite_cmd))
    lim_freno = abs(float(limite_freno))

    cmd_lim = max(-lim_cmd, min(lim_cmd, float(cmd_out))) if math.isfinite(float(cmd_out)) else 0.0
    freno_lim = max(0.0, min(lim_freno, float(freno_out))) if math.isfinite(float(freno_out)) else 0.0
    estado_ok = bool(ok) and math.isfinite(cmd_lim) and math.isfinite(freno_lim)

    estado = EstadoCapas(
        paso=int(paso),
        regimen=str(regimen),
        cmd_out=round(cmd_lim, 6),
        freno_out=round(freno_lim, 6),
        ok=estado_ok,
    )
    return {
        "paso": estado.paso,
        "regimen": estado.regimen,
        "cmd_out": estado.cmd_out,
        "freno_out": estado.freno_out,
        "ok": estado.ok,
    }
