import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from taad_salida import EstadoCapas, Pipeline5Capas


def run_tests() -> None:
    pipe = Pipeline5Capas(retardo_pasos=2, ruido_std=0.0, umbral_degradado=0.40)

    # 1. Paquete válido y régimen normal
    r1 = pipe.ejecutar_paso({"cmd": 0.2, "freno": 0.0, "vel_rel": 0.1}, valor_regimen=0.2)
    assert r1["ok"] is True
    assert r1["regimen"] == "normal"

    # 2. Entrada corrupta (NaN) -> régimen inválido
    r2 = pipe.ejecutar_paso({"cmd": math.nan, "freno": 0.0, "vel_rel": 0.0})
    assert r2["ok"] is False
    assert r2["regimen"] == "invalido"
    assert r2["cmd_out"] == 0.0

    # 3. Salto a régimen degradado
    r3 = pipe.ejecutar_paso({"cmd": 0.8, "freno": 0.5, "vel_rel": 0.2}, valor_regimen=0.8)
    assert r3["ok"] is True
    assert r3["regimen"] == "degradado"
    assert 0.0 <= r3["freno_out"] <= 1.0
    assert -1.0 <= r3["cmd_out"] <= 1.0

    # 4. Dataclass EstadoCapas intacto
    estado = EstadoCapas(paso=3, regimen=r3["regimen"], cmd_out=r3["cmd_out"], freno_out=r3["freno_out"], ok=r3["ok"])
    assert estado.paso == 3

    print("OK test_pipeline_5capas")


if __name__ == "__main__":
    run_tests()
