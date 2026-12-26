# Acopladix / Agplavix

Módulos deterministas de protección y estabilización en Python 3 puro (sin dependencias externas) para software.

**Autor:** José Gómez Miró

## Módulos
- **`acopladix_guard.py` (v0.2.0):** valida entradas (`NaN`/infinitos), aplica límite de paso (`paso_max`) y saturación dura (`limite_min` / `limite_max`), y exige confirmaciones consecutivas de rearme antes de volver a `OK`.
- **`agplavix_guard.py`:** añade historial acotado (`ventana_historial`), rechazo explícito de booleanos y valores no finitos, control de `confirmaciones_rearme` y `forzar_rearme()`.

## Ejemplo
```bash
python3 demo_agplavix.py
```

## Pruebas
```bash
python3 -m unittest discover -v
```
- **`demo_agplavix.py`:** ejemplo ejecutable de estabilización, fallo por `NaN`, rearme e historial.
