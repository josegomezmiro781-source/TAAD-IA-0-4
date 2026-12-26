from dataclasses import dataclass, field
import math
from typing import Any


@dataclass
class ValidacionEsquema:
    valido: bool
    motivo: str
    valor: Any
    ajustado: Any = None
    errores: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return self.valido


def validar_campos_json(
    informe: Any,
    obligatorios: tuple[str, ...],
    tipos_esperados: dict[str, type] | None = None,
) -> tuple[bool, list[str]]:
    if not isinstance(informe, dict):
        return False, ["informe_no_dict"]
    errores: list[str] = []
    for campo in obligatorios:
        if campo not in informe:
            errores.append(f"falta:{campo}")
    if tipos_esperados:
        for campo, tipo in tipos_esperados.items():
            if campo not in informe:
                continue
            valor = informe[campo]
            if tipo is bool:
                valido = isinstance(valor, bool)
            elif tipo is int:
                valido = isinstance(valor, int) and not isinstance(valor, bool)
            else:
                valido = isinstance(valor, tipo)
            if not valido:
                errores.append(f"tipo_{campo}_invalido")
    return len(errores) == 0, errores


class SchemaGuard:
    """Validador de rango numérico y esquemas JSON para pipeline_guard."""

    def __init__(
        self,
        min_permitido: float = float("-inf"),
        max_permitido: float = float("inf"),
        obligatorios: tuple[str, ...] = (),
        tipos_esperados: dict[str, type] | None = None,
    ) -> None:
        self.min_permitido = float(min_permitido)
        self.max_permitido = float(max_permitido)
        self.obligatorios = tuple(obligatorios)
        self.tipos_esperados = dict(tipos_esperados) if tipos_esperados else {}

    def validar(self, valor: Any) -> ValidacionEsquema:
        if isinstance(valor, dict) and self.obligatorios:
            ok, errores = validar_campos_json(valor, self.obligatorios, self.tipos_esperados)
            return ValidacionEsquema(
                valido=ok,
                motivo="ok" if ok else (errores[0] if errores else "esquema_invalido"),
                valor=valor,
                ajustado=valor,
                errores=errores,
            )

        if isinstance(valor, bool) or not isinstance(valor, (int, float)):
            return ValidacionEsquema(
                valido=False,
                motivo="TIPO_INVALIDO",
                valor=valor,
                ajustado=self.min_permitido,
                errores=["TIPO_INVALIDO"],
            )

        val = float(valor)
        if not math.isfinite(val):
            return ValidacionEsquema(
                valido=False,
                motivo="no_finito",
                valor=val,
                ajustado=self.min_permitido,
                errores=["no_finito"],
            )

        if val < self.min_permitido:
            return ValidacionEsquema(
                valido=False,
                motivo="bajo_minimo",
                valor=val,
                ajustado=self.min_permitido,
                errores=["bajo_minimo"],
            )

        if val > self.max_permitido:
            return ValidacionEsquema(
                valido=False,
                motivo="sobre_maximo",
                valor=val,
                ajustado=self.max_permitido,
                errores=["sobre_maximo"],
            )

        return ValidacionEsquema(
            valido=True,
            motivo="ok",
            valor=val,
            ajustado=val,
            errores=[],
        )
