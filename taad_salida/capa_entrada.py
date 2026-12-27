import math
from typing import Any, Dict, Tuple


def validar_entrada(paquete: Dict[str, Any]) -> Tuple[float, float, float, bool]:
    if not isinstance(paquete, dict):
        return 0.0, 0.0, 0.0, False

    cmd = paquete.get("cmd", 0.0)
    freno = paquete.get("freno", 0.0)
    vel_rel = paquete.get("vel_rel", 0.0)

    for valor in (cmd, freno, vel_rel):
        if isinstance(valor, bool) or not isinstance(valor, (int, float)):
            return 0.0, 0.0, 0.0, False
        if not math.isfinite(float(valor)):
            return 0.0, 0.0, 0.0, False

    return float(cmd), float(freno), float(vel_rel), True
