# Acopladix

Núcleo base de protección y estabilización determinista en Python 3 puro para software.

**Autor:** José Gómez Miró

## Módulo actual
- **`acopladix_guard.py` (v0.2.0):** valida entradas (`NaN`/infinitos), aplica límite de paso (`paso_max`) y saturación dura (`limite_min` / `limite_max`), y exige confirmaciones consecutivas de rearme antes de volver al estado `OK` tras un fallo.

## Uso rápido
```python
from acopladix_guard import AcopladixGuard

guard = AcopladixGuard(limite_min=-50.0, limite_max=50.0, paso_max=10.0, confirmaciones_rearme=2)
resultado = guard.estabilizar(25.0)
print(resultado.valor_salida, resultado.estado, resultado.ciclos_restantes_rearme)
```
