# Release v0.5.4 - TAAD-IA-0-4

## Resumen
Resolucion canonica y contencion de rutas en `ci_guard.py` para el corte `v0.5.4`, manteniendo intacta la frontera estable (`ci_check.py`, `guards=39`, `residuos=0`, `extra=OK`).

## Cambios incluidos (`1a975df`)
- `ci_guard.py`: `validar_ruta_contenida` con `resolve()`, comprobacion de `relative_to(base)` y existencia tras resolver.
- `tests_v054_guards.py`: pruebas unitarias para ruta valida, escape de directorio base y ruta inexistente.

## Verificacion
- `python3 -B tests_v052_guards.py` -> `TESTS_V052: OK`
- `python3 -B tests_v053_guards.py` -> `TESTS_V053: OK`
- `python3 -B tests_v054_guards.py` -> `TESTS_V054: OK`
- `python3 -B ci_check.py .` -> `OK: guards=39 residuos=0 extra=OK`
