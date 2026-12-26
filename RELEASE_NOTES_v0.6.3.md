# Release v0.6.3 - TAAD-IA-0-4

## Resumen
Actualizacion del corredor unificado para incluir `tests_v062_esquema_real.py` junto a `v0.5.2`–`v0.6.0`, conservando `ci_check.py .` en `guards=39`, `residuos=0` y `extra=OK`.

## Cambios incluidos
- `run_v05x_v060_suite.py`: integra `tests_v062_esquema_real.py` y emite `SUITE_V052_V062: OK`.

## Verificacion
- `python3 -B run_v05x_v060_suite.py` -> `SUITE_V052_V062: OK (OK: guards=39 residuos=0 extra=OK)`
