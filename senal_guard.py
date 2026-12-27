from __future__ import annotations

def limitar_senal(valor: float, minimo: float = -1.0, maximo: float = 1.0) -> float:
    if minimo > maximo:
        raise ValueError("minimo no puede superar a maximo")
    if valor < minimo:
        return minimo
    if valor > maximo:
        return maximo
    return valor

def autoprueba() -> None:
    assert limitar_senal(0.5) == 0.5
    assert limitar_senal(2.5) == 1.0
    assert limitar_senal(-3.0) == -1.0
