from dataclasses import dataclass


@dataclass(frozen=True)
class EstadoCapas:
    paso: int
    regimen: str
    cmd_out: float
    freno_out: float
    ok: bool
